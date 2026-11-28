# tools/make_https_cert.py
# Phones only share their GPS location with websites opened in https.
# This makes a private "self-signed" certificate so a teammate's phone can open the app in https
# on the same Wi-Fi. Run once from the project folder:   py tools/make_https_cert.py
# The files go to .streamlit/certs/ (private: never share or commit them).

import datetime
import ipaddress
import socket
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

FOLDER = Path(__file__).parent.parent / ".streamlit" / "certs"
FOLDER.mkdir(parents=True, exist_ok=True)

# The computer's local addresses (the phone will use one of them)
addresses = {"127.0.0.1"}
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("10.255.255.255", 1))      # no data is sent; this only finds the Wi-Fi address
    addresses.add(s.getsockname()[0])
    s.close()
except OSError:
    pass

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Baousala local")])
now = datetime.datetime.now(datetime.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
        .serial_number(x509.random_serial_number()).not_valid_before(now)
        .not_valid_after(now + datetime.timedelta(days=30))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost")] +
                                                   [x509.IPAddress(ipaddress.ip_address(a)) for a in addresses]),
                       critical=False)
        .sign(key, hashes.SHA256()))

(FOLDER / "key.pem").write_bytes(key.private_bytes(serialization.Encoding.PEM,
                                                   serialization.PrivateFormat.TraditionalOpenSSL,
                                                   serialization.NoEncryption()))
(FOLDER / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
print("Certificate saved in .streamlit/certs/ for:", ", ".join(sorted(addresses)))
print("On the phone, open:  https://" + max(addresses, key=lambda a: a != "127.0.0.1") + ":8501")
