from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

PaymentMethod = Literal["cash", "upi", "card", "other"]
BillStatus = Literal["open", "closed"]

# money fields: up to 12 digits, 2 decimals, never float
Money = dict(max_digits=12, decimal_places=2)


# ---------- requests ----------

class _Request(BaseModel):
    # reject unknown fields, so a client cannot sneak in staff_uid, bill_status, etc.
    model_config = ConfigDict(extra="forbid")


class OpenBillRequest(_Request):
    cust_uid: int = Field(default=0, ge=0)        # 0 = walk-in customer
    gst_included: bool = False                    # true = prices already include GST


class AddItemRequest(_Request):
    uid_of_product: int = Field(gt=0)
    qty: Decimal = Field(default=Decimal(1), gt=0, max_digits=12, decimal_places=3)
    # None = use the item type's market_price; a lower price is allowed
    # only for manager/admin (checked in the service)
    unit_price: Optional[Decimal] = Field(default=None, ge=0, **Money)


class CloseBillRequest(_Request):
    closing_amount: Decimal = Field(ge=0, **Money)     # the deal agreed with the customer
    manual_discount: Decimal = Field(default=Decimal(0), ge=0, **Money)


class PaymentCreate(_Request):
    amt: Decimal = Field(gt=0, **Money)                # refunds go through the return route
    payment_method: PaymentMethod = "cash"


# ---------- responses ----------

class BillItemOut(BaseModel):
    txn_item_id: int
    uid_of_product: int
    item_name: str                                      # joined from item_type
    qty: Decimal
    unit_price: Decimal
    line_total: Decimal
    gst_rate: Decimal
    gst_amount: Decimal


class PaymentOut(BaseModel):
    txn_payment_id: int
    amt: Decimal
    payment_method: str


class BillOut(BaseModel):
    bill_id: int
    cust_uid: int
    bill_status: BillStatus
    manual_discount: Decimal
    gst_total: Decimal
    gst_included: bool
    closing_amount: Optional[Decimal]                   # None while the bill is open


class BillDetailOut(BillOut):
    items: list[BillItemOut]
    payments: list[PaymentOut]
    subtotal: Decimal                                   # sum of line_total, computed by the server
    total_paid: Decimal                                 # sum of payments
    balance_due: Optional[Decimal]                      # closing_amount - total_paid; None while open