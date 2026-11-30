import re, os
from parsers.generic.line_reconstructor import group_words_by_line, get_zone_text
from parsers.generic.date_parser import to_iso_date
from parsers.generic.amount_parser import parse_amount_cents
from extraction.pdf_extractor import ExtractedDocument, ExtractedWord
from schemas.transaction import Transaction
from parsers.generic.column_layout import ColumnLayout
from dotenv import load_dotenv

load_dotenv()

SECONDARY_BANK_LAYOUT = ColumnLayout(
    date=(46, 88),
    date_valeur=(375, 417),
    operation=(94, 368),
    debit=(441, 480),
    credit=(506, 547),
)

SECONDARY_BANK= os.getenv('SECONDARY_BANK')

class SecondaryBankParser:
    def can_parse(self, document: ExtractedDocument) -> bool:
        text = " ".join(
            word.text
            for page in document.pages[:2]
            for word in page.words
        ).lower()

        return SECONDARY_BANK in text

    def parse(
        self,
        document: ExtractedDocument,
    ) -> list[Transaction]:

        transactions = []

        for page in document.pages:
            transactions.extend(
                self.parse_page(
                    words=page.words,
                    page_number=page.page_number,
                )
            )

        return transactions


    def parse_page(
        self,
        words: list[ExtractedWord],
        page_number: int,
    ) -> list[Transaction]:
        lines = group_words_by_line(words)

        transactions = []

        for i, line in enumerate(lines):
            operation_date, value_date = self.parse_similary_dates(line)

            if not operation_date:
                continue

            operation = get_zone_text(
                line,
                SECONDARY_BANK_LAYOUT.operation,
            )

            if not operation.strip():
                continue

            debit = parse_amount_cents(
                get_zone_text(line, SECONDARY_BANK_LAYOUT.debit)
            )

            credit = parse_amount_cents(
                get_zone_text(line, SECONDARY_BANK_LAYOUT.credit)
            )

            if debit is None and credit is None:
                continue

            transaction = Transaction(
                date=operation_date,
                date_valeur=to_iso_date(value_date),
                operation=operation,
                debit_cents=debit,
                credit_cents=credit,
                source_page=page_number,
                status="needs_review",
            )

            transactions.append(transaction)

        return transactions


    def parse_similary_dates(
        self,
        words: list[ExtractedWord],
    ) -> tuple[str | None, str | None]:

        operation_date = None
        value_date = None

        for word in words:
            text = word.text.strip()

            if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", text):
                continue

            x = word.x0

            if 46 <= x < 88:
                operation_date = text

            elif 375 <= x < 417:
                value_date = text

        return operation_date, value_date