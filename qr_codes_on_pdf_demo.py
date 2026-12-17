# Topic: Put QR codes on real-life PDF documents - a payment QR on an invoice, entrance and calendar codes on a ticket,
# a contact card on a letter and a verification link on every certificate page. Uses GroupDocs.Signature for Python via .NET.
# All names, numbers and addresses in this sample are fictional.

import os
import sys
from datetime import datetime

import groupdocs.signature as gs
from groupdocs.pydrawing import Color
from groupdocs.signature import Signature
from groupdocs.signature.domain import (
    Background,
    Border,
    DashStyle,
    HorizontalAlignment,
    Padding,
    QrCodeTypes,
    TextMatchType,
    VerticalAlignment,
)
from groupdocs.signature.domain.extensions import EPC, Address, Event, VCard
from groupdocs.signature.options import QrCodeSearchOptions, QrCodeSignOptions

DOCS = "documents"
RESULT = "Result"

BRAND_BLUE = Color.from_argb(31, 78, 121)
BRAND_LIGHT = Color.from_argb(234, 241, 248)

CERTIFICATE_URL = "https://verify.example.org/c/BA-2026-55812"
PAYMENT_IBAN = "DE50000000000123456789"
PAYMENT_AMOUNT = 1284.50


def apply_license() -> None:
    # Point this at your .lic file to remove evaluation limits.
    # Get a free temporary licence: https://purchase.groupdocs.com/temporary-license
    license_path = "REPLACE_WITH_YOUR_LICENSE_PATH"
    if os.path.exists(license_path):
        gs.License().set_license(license_path)
        print("[license] applied")
    else:
        print("[license] no licence set - running in evaluation mode")


def report(case_name: str, count: int, output: str) -> None:
    print(f"{case_name}: {count} code(s) -> {output}")


def add_payment_qr_to_invoice(source_path: str, output_path: str) -> int:
    """
    Adds a SEPA payment QR code (EPC "GiroCode") to the payment box of an invoice.

    Remarks:
        The QR content is built from an EPC object, not from a hand-written string: GroupDocs.Signature
        encodes the beneficiary, IBAN, BIC, amount and payment reference in the format that banking apps read.
        The code is placed with absolute left/top values inside the empty right part of the payment box.
    """
    with Signature(source_path) as signature:
        payment = EPC()
        payment.name = "Bluefield Office Supplies GmbH"
        payment.iban = PAYMENT_IBAN
        payment.bic = "EXMPDEFFXXX"
        payment.amount = PAYMENT_AMOUNT
        payment.remittance = "INV-2026-10457"
        payment.information = "Invoice INV-2026-10457, customer C-30871"

        options = QrCodeSignOptions()
        options.encode_type = QrCodeTypes.QR
        options.data = payment
        options.left = 420
        options.top = 672
        options.width = 100
        options.height = 100

        return len(signature.sign(output_path, options).succeeded)


def add_ticket_qr_codes(source_path: str, output_path: str) -> int:
    """
    Adds three codes to an event ticket: a large branded entrance QR, a small "add to calendar" QR and a rotated Aztec code on the stub.

    Remarks:
        Shows styling options: fore_color, a light Background, a solid Border and inner_margins (quiet zone)
        for the entrance code. The calendar code is built from an Event object, so a phone camera offers to
        save the event. The stub uses QrCodeTypes.AZTEC turned 90 degrees with rotation_angle.
        All three options go to one sign call as a list.
    """
    with Signature(source_path) as signature:
        entrance = QrCodeSignOptions("TICKET:HLDC26-A7K3-0198;PASS:FULL-2D;SEAT:F21", QrCodeTypes.QR)
        entrance.left = 292
        entrance.top = 140
        entrance.width = 108
        entrance.height = 108
        entrance.fore_color = BRAND_BLUE
        entrance_background = Background()
        entrance_background.color = BRAND_LIGHT
        entrance.background = entrance_background
        entrance_border = Border()
        entrance_border.visible = True
        entrance_border.color = BRAND_BLUE
        entrance_border.weight = 1.5
        entrance_border.dash_style = DashStyle.SOLID
        entrance.border = entrance_border
        entrance.inner_margins = Padding(6)

        event = Event()
        event.title = "Harbor Lights Developer Conference 2026"
        event.location = "Silverbay Convention Hall, Hall C, Lakemoor"
        event.description = "Full pass, row F seat 21 (fictional event)"
        event.start_date = datetime(2026, 3, 14, 8, 30, 0)
        event.end_date = datetime(2026, 3, 15, 18, 0, 0)

        calendar = QrCodeSignOptions()
        calendar.encode_type = QrCodeTypes.QR
        calendar.data = event
        calendar.left = 330
        calendar.top = 282
        calendar.width = 66
        calendar.height = 66

        stub = QrCodeSignOptions("HLDC26-A7K3-0198-STUB", QrCodeTypes.AZTEC)
        stub.left = 450
        stub.top = 200
        stub.width = 82
        stub.height = 82
        stub.rotation_angle = 90
        stub_background = Background()
        stub_background.color = Color.white
        stub.background = stub_background
        stub.inner_margins = Padding(4)

        return len(signature.sign(output_path, [entrance, calendar, stub]).succeeded)


def add_contact_qr_to_letter(source_path: str, logo_path: str, output_path: str) -> int:
    """
    Adds a contact card QR code (vCard) with the company logo in the middle to the top right corner of a letter.

    Remarks:
        The content comes from a VCard object, so scanning it saves the sender as a phone contact.
        The logo is passed as an open file with logo_stream; the code is placed with horizontal_alignment,
        vertical_alignment and a margin instead of absolute coordinates, so it stays in the corner on
        any page size.
    """
    with Signature(source_path) as signature, open(logo_path, "rb") as logo:
        address = Address()
        address.street = "Harbor Lane 17"
        address.city = "Lakemoor"
        address.zip = "48213"
        address.country = "Freeland"

        card = VCard()
        card.first_name = "Mira"
        card.last_name = "Kovalen"
        card.company = "Bluefield Office Supplies GmbH"
        card.job_title = "Partnerships Manager"
        card.work_phone = "+1 555 0142"
        card.email = "mira.kovalen@example.com"
        card.url = "https://www.example.com"
        card.work_address = address

        options = QrCodeSignOptions()
        options.encode_type = QrCodeTypes.QR
        options.data = card
        options.logo_stream = logo
        options.width = 96
        options.height = 96
        options.horizontal_alignment = HorizontalAlignment.RIGHT
        options.vertical_alignment = VerticalAlignment.TOP
        options.margin = Padding(right=40, top=96)

        return len(signature.sign(output_path, options).succeeded)


def add_verification_qr_to_all_pages(source_path: str, output_path: str) -> int:
    """
    Adds the same verification link as a QR code to every page of a two-page certificate.

    Remarks:
        all_pages = True repeats one option on each page, so a reader can check any single page online.
        The code sits in the bottom left corner by alignment and margin, in the brand colour and slightly
        transparent so it does not dominate the certificate design.
    """
    with Signature(source_path) as signature:
        options = QrCodeSignOptions(CERTIFICATE_URL, QrCodeTypes.QR)
        options.all_pages = True
        options.width = 80
        options.height = 80
        options.horizontal_alignment = HorizontalAlignment.LEFT
        options.vertical_alignment = VerticalAlignment.BOTTOM
        options.margin = Padding(left=58, bottom=92)
        options.fore_color = BRAND_BLUE
        options.transparency = 0.1

        return len(signature.sign(output_path, options).succeeded)


def read_payment_qr(signed_path: str) -> bool:
    """
    Reads the payment QR code back from the signed invoice and prints the decoded payment data.

    Remarks:
        search with QrCodeSearchOptions finds the code. An EPC payload is plain text with one field per line
        in a fixed order (service tag BCD, version, charset, SCT, BIC, name, IBAN, amount, purpose,
        reference, remittance, information), so the fields are read from the lines of the decoded text.
        This is how an accounts team can check an invoice before it is sent. Returns True when the IBAN
        and amount match.
    """
    with Signature(signed_path) as signature:
        options = QrCodeSearchOptions()
        options.all_pages = True

        for qr in signature.search([options]).signatures:
            lines = qr.text.splitlines()
            if len(lines) < 11 or lines[0] != "BCD":
                continue

            name, iban, amount, remittance = lines[5], lines[6], lines[7], lines[10]
            amount_value = float(amount.replace("EUR", ""))
            print(f"Payment QR on page {qr.page_number}: {name}, IBAN {iban}, {amount_value:.2f} EUR, ref {remittance}")
            return iban == PAYMENT_IBAN and abs(amount_value - PAYMENT_AMOUNT) < 0.001

    print("Payment QR not found")
    return False


def read_verification_qr(signed_path: str) -> int:
    """
    Finds the verification QR codes in the signed certificate and prints the page and link of each.

    Remarks:
        Uses QrCodeSearchOptions with all_pages and a TextMatchType.CONTAINS match on the link.
        Returns the number of codes found; two are expected, one per page.
    """
    with Signature(signed_path) as signature:
        options = QrCodeSearchOptions()
        options.all_pages = True
        options.text = "verify.example.org"
        options.match_type = TextMatchType.CONTAINS

        found = signature.search([options]).signatures
        for qr in found:
            print(f"Verification QR on page {qr.page_number}: {qr.text}")

        return len(found)


def main() -> int:
    os.makedirs(RESULT, exist_ok=True)
    apply_license()

    invoice = os.path.join(DOCS, "invoice.pdf")
    ticket = os.path.join(DOCS, "event-ticket.pdf")
    letter = os.path.join(DOCS, "business-letter.pdf")
    certificate = os.path.join(DOCS, "certificate.pdf")
    logo = os.path.join(DOCS, "logo.png")

    for path in (invoice, ticket, letter, certificate, logo):
        if not os.path.exists(path):
            print(f"Missing input: {os.path.abspath(path)}", file=sys.stderr)
            return 1

    signed_invoice = os.path.join(RESULT, "invoice-with-payment-qr.pdf")
    signed_ticket = os.path.join(RESULT, "event-ticket-with-qr-codes.pdf")
    signed_letter = os.path.join(RESULT, "business-letter-with-contact-qr.pdf")
    signed_certificate = os.path.join(RESULT, "certificate-with-verification-qr.pdf")

    report("Invoice: SEPA payment QR", add_payment_qr_to_invoice(invoice, signed_invoice), signed_invoice)
    report("Ticket: entrance QR, calendar QR, Aztec stub", add_ticket_qr_codes(ticket, signed_ticket), signed_ticket)
    report("Letter: vCard QR with logo", add_contact_qr_to_letter(letter, logo, signed_letter), signed_letter)
    report("Certificate: verification QR on all pages",
           add_verification_qr_to_all_pages(certificate, signed_certificate), signed_certificate)

    print()
    payment_ok = read_payment_qr(signed_invoice)
    verify_found = read_verification_qr(signed_certificate)

    return 0 if payment_ok and verify_found > 0 else 2


if __name__ == "__main__":
    sys.exit(main())
