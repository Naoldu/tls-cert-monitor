#!/usr/bin/env python3
"""
make_cert.py - creates the test certificates for the drill.

  python3 scripts/make_cert.py --ca            create the local test CA (only once)
  python3 scripts/make_cert.py NAME DAYS       issue a certificate for NAME, valid for DAYS
                                               (a negative number makes an already expired one)

Example:  python3 scripts/make_cert.py pay-api -1    ->  pay-api certificate that expired yesterday
"""
import datetime
import os
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

CERT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "certs")
CA_CRT = os.path.join(CERT_DIR, "ca.crt")
CA_KEY = os.path.join(CERT_DIR, "ca.key")


def write_key(key, path):
    with open(path, "wb") as f:
        f.write(key.private_bytes(serialization.Encoding.PEM,
                                  serialization.PrivateFormat.TraditionalOpenSSL,
                                  serialization.NoEncryption()))
    os.chmod(path, 0o644)  # readable by nginx inside the container (test keys only)


def write_cert(cert, path):
    with open(path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))


def make_ca():
    if os.path.exists(CA_CRT):
        print("CA already exists, keeping it")
        return
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Cert Drill Test CA")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name).issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=3650))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(x509.KeyUsage(digital_signature=False, content_commitment=False,
                                     key_encipherment=False, data_encipherment=False,
                                     key_agreement=False, key_cert_sign=True, crl_sign=True,
                                     encipher_only=False, decipher_only=False), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
        .sign(key, hashes.SHA256())
    )
    write_key(key, CA_KEY)
    write_cert(cert, CA_CRT)
    print("created test CA")


def make_cert(name, days):
    with open(CA_KEY, "rb") as f:
        ca_key = serialization.load_pem_private_key(f.read(), password=None)
    with open(CA_CRT, "rb") as f:
        ca_cert = x509.load_pem_x509_certificate(f.read())

    now = datetime.datetime.now(datetime.timezone.utc)
    if days < 0:
        start = now - datetime.timedelta(days=30)   # expired: valid 30 days ago, ended in the past
    else:
        start = now - datetime.timedelta(hours=1)
    end = now + datetime.timedelta(days=days)

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    cert = (
        x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, f"{name}.local")]))
        .issuer_name(ca_cert.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(start)
        .not_valid_after(end)
        .add_extension(x509.SubjectAlternativeName([
            x509.DNSName("nginx"), x509.DNSName("localhost"), x509.DNSName(f"{name}.local")]),
            critical=False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),
                       critical=False)
        .sign(ca_key, hashes.SHA256())
    )
    write_key(key, os.path.join(CERT_DIR, f"{name}.key"))
    write_cert(cert, os.path.join(CERT_DIR, f"{name}.crt"))
    print(f"issued {name}: expires {end:%Y-%m-%d %H:%M} UTC ({days} days)")


if __name__ == "__main__":
    os.makedirs(CERT_DIR, exist_ok=True)
    if len(sys.argv) == 2 and sys.argv[1] == "--ca":
        make_ca()
    elif len(sys.argv) == 3:
        make_cert(sys.argv[1], int(sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(1)
