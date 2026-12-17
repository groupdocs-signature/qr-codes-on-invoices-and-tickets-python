# QR Codes on Invoices, Tickets and Certificates in Python

[![Product Page](https://img.shields.io/badge/Product%20Page-2865E0?style=for-the-badge&logo=appveyor&logoColor=white)](https://products.groupdocs.com/signature/python-net/)
[![Docs](https://img.shields.io/badge/Docs-2865E0?style=for-the-badge&logo=Hugo&logoColor=white)](https://docs.groupdocs.com/signature/python-net/)
[![Blog](https://img.shields.io/badge/Blog-2865E0?style=for-the-badge&logo=WordPress&logoColor=white)](https://blog.groupdocs.com/categories/groupdocs.signature-product-family/)
[![Free Support](https://img.shields.io/badge/Free%20Support-2865E0?style=for-the-badge&logo=Discourse&logoColor=white)](https://forum.groupdocs.com/c/signature/13)
[![Temporary License](https://img.shields.io/badge/Temporary%20License-2865E0?style=for-the-badge&logo=rocket&logoColor=white)](https://purchase.groupdocs.com/temp-license/100124)

## Overview

QR code signing is a GroupDocs.Signature capability for Python via .NET that draws a QR code
onto a page of an existing document and encodes structured data into it when you assign a typed
payload to the options. This repository applies it to four documents a business sends out: a SEPA
payment code on an invoice, three codes on an event ticket, a contact card with a logo on a
letter, and one verification link on every page of a two-page certificate.

The run ends by reading two of those codes back out of the finished files, and that is where the
Python version differs from the .NET one. The binding has no typed `get_data` for EPC, so the
payment payload is read as the text it really is - an EPC block with one field per line.

Everything was run with GroupDocs.Signature for Python via .NET 26.12.0. All names, numbers and
addresses in the inputs are fictional.

## Technology Stack

- **Platform**: Python 3 through the Python via .NET bindings
- **Product**: GroupDocs.Signature for Python via .NET 26.12.0
- **Drawing types**: `groupdocs.pydrawing.Color`, the binding's own colour type
- **Payload types**: `EPC`, `Event`, `VCard` and `Address` from
  `groupdocs.signature.domain.extensions`

## Problem Statement

The usual way to put a QR code on a PDF in Python is two libraries: one generates a PNG, another
places it on the page. Each half brings a problem. The payload has to be written out by hand - an
EPC payment block, an iCalendar body, a vCard - and one field in the wrong order gives you a code
that scans into nothing a banking app recognises. The placement is in whatever unit the PDF
library uses, with a temporary image file in between.

Reading the codes back is the step that gets skipped, because doing it with those two libraries
means rasterising pages and running a decoder. Without it a wrong IBAN travels out with the whole
batch.

## Solution Overview

GroupDocs.Signature treats the code as a signature on the document, so one `sign` call takes the
source file, one or more option objects, and writes the result. Key technical points:

- **Typed payloads**: assign an `EPC`, `Event` or `VCard` instance to `options.data` and the
  library writes the encoded format.
- **Two placement models**: absolute `left`/`top` when the page has a box the code must sit in,
  or `horizontal_alignment` plus `vertical_alignment` and a `margin` when it has to stay in a
  corner at any page size.
- **One call, many codes**: `sign(path, [a, b, c])` writes a list of options in one pass.
- **Appearance in the same object**: `fore_color`, `background`, `border`, `inner_margins`,
  `transparency`, `rotation_angle` and `logo_stream`.
- **Search returns a result**: `signature.search([options]).signatures` gives the codes found,
  each with `page_number` and `text`.

## Prerequisites

Before running the sample, make sure you have:

- **Python** - version 3 with pip; the GroupDocs wheel caps below the newest CPython
- **Package** - `groupdocs-signature-net` 26.12.0, the only entry in `requirements.txt`
- **Documents** - four PDFs and a logo image, included under `documents/`
- **Licence** - optional; evaluation mode accepts documents of up to 2 pages, which covers every
  input here

## Getting Started

### Installation

```bash
python -m venv .venv
pip install -r requirements.txt
```

Activate the environment first: `.venv\Scripts\activate` on Windows,
`source .venv/bin/activate` on Linux and macOS.

### Configuration

1. Run `python qr_codes_on_pdf_demo.py` from the project folder. It reads from `documents/` and
   writes to `Result/`, creating that folder if needed.
2. To sign with a licence, replace `REPLACE_WITH_YOUR_LICENSE_PATH` in the `apply_license`
   function with the path to your `.lic` file. Never commit it; `.gitignore` excludes `*.lic`.
3. Nothing else is configurable by design - the coordinates in each method belong to the document
   they target.

## Repository Structure

```
qr-codes-on-invoices-and-tickets-python/
│
├── qr_codes_on_pdf_demo.py     all six methods plus main()
├── requirements.txt            groupdocs-signature-net 26.12.0
└── documents/
    ├── invoice.pdf             payment box left empty for the code
    ├── event-ticket.pdf        one page, stub on the right
    ├── business-letter.pdf     letterhead with a free top-right corner
    ├── certificate.pdf         two pages
    └── logo.png                drawn in the middle of the contact code
```

### File Descriptions

- `qr_codes_on_pdf_demo.py` - one module, four signing methods, two readers, and a `main()` that
  checks the inputs exist, runs all six and returns a non-zero exit code when a read-back fails.
- `documents/` - the fictional source documents. The outputs land in `Result/`, which is
  gitignored because each run rewrites it.

## Code Implementation

### Implementation: a payment code from an EPC object

```python
with Signature(source_path) as signature:
    payment = EPC()
    payment.name = "Bluefield Office Supplies GmbH"
    payment.iban = PAYMENT_IBAN
    payment.bic = "EXMPDEFFXXX"
    payment.amount = PAYMENT_AMOUNT
    payment.remittance = "INV-2026-10457"

    options = QrCodeSignOptions()
    options.encode_type = QrCodeTypes.QR
    options.data = payment
    options.left = 420
    options.top = 672
    options.width = 100
    options.height = 100

    return len(signature.sign(output_path, options).succeeded)
```

#### Technical Details

`EPC` is the European Payments Council payload behind a GiroCode. Properties go in, and a banking
app reads the finished code as a prepared transfer. The binding builds objects field by field -
there is no initializer syntax - so the payload is assembled and then assigned to `options.data`.

Absolute `left`/`top` suit this document because the invoice already has an empty area inside its
payment box. `sign` returns a result whose `succeeded` collection holds what was written, so
`len(...)` is the count worth checking rather than assuming.

### Implementation: three codes in one call

```python
entrance = QrCodeSignOptions("TICKET:HLDC26-A7K3-0198;PASS:FULL-2D;SEAT:F21", QrCodeTypes.QR)
entrance.left = 292
entrance.top = 140
entrance.width = 108
entrance.height = 108
entrance.fore_color = BRAND_BLUE
entrance_background = Background()
entrance_background.color = BRAND_LIGHT
entrance.background = entrance_background
entrance.inner_margins = Padding(6)

stub = QrCodeSignOptions("HLDC26-A7K3-0198-STUB", QrCodeTypes.AZTEC)
stub.rotation_angle = 90
stub.inner_margins = Padding(4)

return len(signature.sign(output_path, [entrance, calendar, stub]).succeeded)
```

#### Technical Details

Three codes, one `sign` call with a list. The entrance code is branded with `fore_color`, a
`Background`, a `Border` and `inner_margins` - the last of those is the quiet zone, the clear band
between the pattern and the frame. It is not set by default, so a styled code should set it.

The calendar code, left out above, carries an `Event` with `start_date` and `end_date` as plain
`datetime` values. The stub is `QrCodeTypes.AZTEC` turned 90 degrees, because the stub on this
ticket is a narrow vertical strip. Note the enum spelling: members are upper case in this binding,
`AZTEC` rather than `Aztec`.

### Implementation: a contact card with a logo

```python
with Signature(source_path) as signature, open(logo_path, "rb") as logo:
    card = VCard()
    card.first_name = "Mira"
    card.last_name = "Kovalen"
    card.company = "Bluefield Office Supplies GmbH"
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
```

#### Technical Details

`logo_stream` takes a file object; one `with` statement opens the document and the logo and
closes both when signing is done. QR error correction is what lets a logo
sit over the middle of the pattern; a large logo on a long payload is where that tolerance runs
out, so test a real scan after changing either.

Alignment with a `margin` keeps the code in the corner whatever the page size is. `Padding` takes
positional or keyword arguments, so `Padding(6)` and `Padding(right=40, top=96)` are both valid.

### Implementation: one code on every page

```python
options = QrCodeSignOptions(CERTIFICATE_URL, QrCodeTypes.QR)
options.all_pages = True
options.width = 80
options.height = 80
options.horizontal_alignment = HorizontalAlignment.LEFT
options.vertical_alignment = VerticalAlignment.BOTTOM
options.margin = Padding(left=58, bottom=92)
options.fore_color = BRAND_BLUE
options.transparency = 0.1
```

#### Technical Details

`all_pages` repeats one option on each page, so a single page separated from a certificate still
links back to the issuer. `transparency` of 0.1 keeps the code from fighting a decorated
background. In a test with the open-source zxing decoder a QR code still read at 0.5 and failed at
0.7, so scan a printed page before going high.

### Implementation: reading the payment data back

```python
options = QrCodeSearchOptions()
options.all_pages = True

for qr in signature.search([options]).signatures:
    lines = qr.text.splitlines()
    if len(lines) < 11 or lines[0] != "BCD":
        continue

    name, iban, amount, remittance = lines[5], lines[6], lines[7], lines[10]
    amount_value = float(amount.replace("EUR", ""))
    return iban == PAYMENT_IBAN and abs(amount_value - PAYMENT_AMOUNT) < 0.001
```

#### Technical Details

This is the one place where the Python code is longer than its .NET counterpart. There is no
typed `get_data` for EPC in the binding, so the payload is read as the text it is: a service tag
`BCD` on line one, then version, character set, `SCT`, BIC, name, IBAN, amount, purpose, reference
and remittance in fixed positions. Guarding on the line count and the service tag first is what
keeps the loop safe when a document holds other kinds of code.

`search` takes a list of option objects and returns a result, so the codes come from
`.signatures` rather than from the call itself.

### Implementation: counting the verification codes

```python
options = QrCodeSearchOptions()
options.all_pages = True
options.text = "verify.example.org"
options.match_type = TextMatchType.CONTAINS

found = signature.search([options]).signatures
for qr in found:
    print(f"Verification QR on page {qr.page_number}: {qr.text}")

return len(found)
```

#### Technical Details

Filtering inside the search with `text` and `match_type` keeps the result small on a long
document, and `page_number` on each hit is what lets you say which page is missing its code when
the count comes back short.

## What is different from the .NET version of this sample?

One thing, and it is the read-back. .NET decodes the payment code with `GetData<EPC>()` and
compares object fields; Python has no typed equivalent, so the sample splits `qr.text` and reads the EPC
fields by position after checking the `BCD` service tag. Everything else - payload objects,
placement, styling, `all_pages` - maps across with snake_case names.

## Best Practices

Build the payload as an object rather than a string. The format is the library's problem then,
and the fields you set are the fields a phone will show.

Keep `inner_margins` whenever you add a background or a border, and scan a printed page before
raising `transparency`.

Check the count `sign` returns; the sample prints it per document. It does not catch placement: a
code at coordinates far outside the page is still counted as signed.

Read at least one finished document back in the same run. I kept that step when porting this from
.NET even though it got longer here, because it is the cheapest check that the payload is right. It
is not a phone test - the GroupDocs reader is more tolerant than a phone camera - so scan a printed
page when you change sizes or styling.

Guard the EPC parse on `lines[0] != "BCD"` and on the line count. A document can hold several kinds
of QR code, and a positional read of the wrong payload is worse than no read at all.

## Additional Resources

For more about QR codes with GroupDocs.Signature for Python via .NET:

* **Four Documents, Four QR Code Jobs in Python** - the same build with the payload formats and the
  EPC parsing explained:
  [Read the article](https://blog.groupdocs.com/signature/qr-codes-on-pdf-invoices-tickets-payments-python-net/)

* **QR Codes on Invoices, Tickets and Certificates: Integration Guide** - the integration patterns
  and a production checklist:
  [Read the article](https://docs.groupdocs.com/signature/python-net/use-cases/qr-codes-on-pdf-invoices-tickets-payments/)

* **The Same Build in C#** - the .NET version of this repository, where the read-back uses
  `GetData<EPC>()`:
  [Read the article](https://docs.groupdocs.com/signature/net/use-cases/qr-codes-on-pdf-invoices-tickets-payments/)

* **eSign a Document with a QR Code Signature in Python** - the full `QrCodeSignOptions` surface:
  [Read the article](https://docs.groupdocs.com/signature/python-net/esign-document-with-qr-code-signature/)

* **Search for QR Code e-Signatures** - finding codes in a finished document:
  [Read the article](https://docs.groupdocs.com/signature/python-net/search-for-qr-code-e-signatures/)

* **Generate a QR Code and Sign a Document Using Python** - the short introduction to the same API:
  [Read the article](https://docs.groupdocs.com/signature/python-net/how-to-generate-qrcode-and-sign-document-using-python/)

## Keywords

`qr code pdf python`, `qr code python`, `groupdocs signature`, `epc qr code`, `girocode`, `sepa
payment qr`, `vcard qr code`, `event qr code`, `aztec code`, `qr code with logo`, `qr code all
pages`, `qr code search`, `epc payload parsing`, `invoice payment code`, `event ticket qr`,
`certificate verification qr`, `quiet zone`, `rotation angle`, `python via .net`, `pdf signing`

## Support

For technical support, visit:
- [Free Support Forum](https://forum.groupdocs.com/c/signature/13)
- [Product Documentation](https://docs.groupdocs.com/signature/python-net/)
- [API Reference](https://reference.groupdocs.com/signature/python-net/)
- [Get Temporary License](https://purchase.groupdocs.com/temp-license/100124)
