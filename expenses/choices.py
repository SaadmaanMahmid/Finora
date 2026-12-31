from django.db import models

class PaymentMethod(models.TextChoices):
    CASH = "CASH", "Cash"
    CREDIT_CARD = "CREDIT_CARD", "Credit Card"
    DEBIT_CARD = "DEBIT_CARD", "Debit Card"
    BANK_TRANSFER = "BANK_TRANSFER", "Bank Transfer"
    E_TRANSFER = "E_TRANSFER", "Interac e-Transfer"
    DIGITAL_WALLET = "DIGITAL_WALLET", "Digital Wallet"
    CHEQUE = "CHEQUE", "Cheque"
    OTHER = "OTHER", "Other"