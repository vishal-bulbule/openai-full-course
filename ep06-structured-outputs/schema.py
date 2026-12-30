from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    amount: float


class InvoiceData(BaseModel):
    vendor_name: str
    invoice_number: str
    invoice_date: date
    currency: Literal["USD", "EUR", "GBP", "INR"]
    line_items: list[LineItem]
    subtotal: float
    tax: float
    total: float


class Invoice(BaseModel):
    # The exit: without it, the schema forces the model to fill every field, even for a letter
    is_invoice: bool = Field(description="false if the document is not an invoice")
    invoice: InvoiceData | None = Field(description="null when is_invoice is false")


def business_rules(inv: InvoiceData) -> list[str]:
    # What the schema can't express. The model never gets the last word on money.
    problems = []
    if abs(sum(item.amount for item in inv.line_items) - inv.subtotal) > 0.01:
        problems.append("line items don't add up to the subtotal")
    if abs(inv.subtotal + inv.tax - inv.total) > 0.01:
        problems.append("subtotal + tax is not the total")
    if inv.invoice_date > date.today():
        problems.append("invoice is dated in the future")
    if inv.currency != "USD":
        problems.append(f"{inv.currency} invoice needs FX review")
    return problems
