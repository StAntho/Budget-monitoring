from parsers.banks.current_bank import CurrentBankParser
from parsers.banks.secondary_bank import SecondaryBankParser
from parsers.banks.old_bank import OldBankParser
from extraction.pdf_extractor import ExtractedDocument
from parsers.base import BaseParser


class ParserRegistry:
    def __init__(
        self,
        parsers: list[BaseParser] | None = None,
    ):
        self.parsers = (parsers 
        if parsers is not None
        else [
            CurrentBankParser(),
            SecondaryBankParser(),
            OldBankParser(),
        ])

    def register(
        self,
        parser: BaseParser,
    ) -> None:
        self.parsers.append(parser)


    def select(
        self,
        document: ExtractedDocument,
    ) -> BaseParser:
        for parser in self.parsers:
            result = parser.can_parse(document)

            print(
                f"{parser.__class__.__name__} : {result}"
            )

            if result:
                print(f"Parser sélectionné : {parser.__class__.__name__}")
                return parser

        raise ValueError(
            f"Aucun parser compatible avec {document.filename}."
        )