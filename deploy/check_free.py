#!/usr/bin/env python3
"""Falla (exit 1) si hay en la cuenta de Oracle algo que no entra en Always Free.

Requiere el OCI CLI configurado (~/.oci/config). Uso: python3 check_free.py <tenancy_ocid>
Límites: https://docs.oracle.com/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
"""
import json, subprocess, sys

FREE_SHAPES = {"VM.Standard.A1.Flex", "VM.Standard.E2.1.Micro"}
MAX_A1_OCPUS, MAX_A1_GB, MAX_DISK_GB = 4, 24, 200


def oci(*args):
    out = subprocess.run(["oci", *args, "--all"], check=True, capture_output=True, text=True).stdout
    return json.loads(out)["data"] if out.strip() else []


def problems(instances, boot_gb, block_gb):
    p = [f"forma de pago: {i['display-name']} ({i['shape']})" for i in instances if i["shape"] not in FREE_SHAPES]
    a1 = [i for i in instances if i["shape"] == "VM.Standard.A1.Flex"]
    ocpus = sum(i["shape-config"]["ocpus"] for i in a1)
    gb = sum(i["shape-config"]["memory-in-gbs"] for i in a1)
    if ocpus > MAX_A1_OCPUS or gb > MAX_A1_GB:
        p.append(f"A1 por encima del límite: {ocpus} OCPU, {gb} GB")
    if boot_gb + block_gb > MAX_DISK_GB:
        p.append(f"disco por encima de {MAX_DISK_GB} GB: {boot_gb + block_gb} GB")
    return p


def main(tenancy):
    alive = lambda xs: [x for x in xs if x["lifecycle-state"] not in ("TERMINATED", "TERMINATING")]
    instances = alive(oci("compute", "instance", "list", "-c", tenancy, "--compartment-id-in-subtree", "true"))
    ads = [a["name"] for a in oci("iam", "availability-domain", "list", "-c", tenancy)]
    boot = sum(v["size-in-gbs"] for ad in ads for v in alive(oci("bv", "boot-volume", "list", "-c", tenancy, "--availability-domain", ad)))
    block = sum(v["size-in-gbs"] for v in alive(oci("bv", "volume", "list", "-c", tenancy)))
    p = problems(instances, boot, block)
    print("\n".join(p) or f"ok: {len(instances)} instancias, {boot + block} GB de disco, todo Always Free")
    sys.exit(1 if p else 0)


if __name__ == "__main__":
    main(sys.argv[1])
