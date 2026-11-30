"""Modèles Pydantic : corps de requête et réponses de l'API (visibles dans /docs)."""
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, Field, StringConstraints

# Contrôle de forme volontairement simple : évite la dépendance optionnelle email-validator
# (EmailStr), absente de nombreux environnements Python préinstallés (Anaconda, Homebrew…).
Email = Annotated[str, StringConstraints(strip_whitespace=True, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]

OrderStatus = Literal["En attente de validation", "Validée", "En cours de livraison", "Terminée", "Annulée"]
TicketStatus = Literal["Nouveau", "En cours", "En attente", "Terminé"]
Sentiment = Literal["Positif", "Neutre", "Inquiet", "Mécontent", "Critique"]


# ---------- Catalogue ----------
class Product(BaseModel):
    id: int
    category: str
    name: str
    description: str
    unit_price_ht: float
    unit_price_ttc: float
    unit_label: str = Field(description="an (accompagnement annuel), siège / an, session ou jour")
    undiscounted_price_ht: Optional[float] = Field(default=None, description="Prix avant remise, s'il y en a une")
    pricing_note: Optional[str] = Field(default=None, description="Détail du calcul du prix")


# ---------- Clients ----------
class Customer(BaseModel):
    id: int
    company_name: str
    contact_name: str
    job_title: Optional[str] = None
    email: str
    sector: Optional[str] = None
    city: Optional[str] = None
    created_at: str


class LoginRequest(BaseModel):
    email: Email = Field(examples=["c.vasseur@valdeloire-indus.fr"])


class RegisterRequest(BaseModel):
    company_name: str = Field(min_length=2, examples=["Atelier Numérique du Vexin"])
    contact_name: str = Field(min_length=2, examples=["Lucie Ferrand"])
    email: Email = Field(examples=["l.ferrand@atelier-vexin.fr"])
    job_title: Optional[str] = None
    sector: Optional[str] = None
    city: Optional[str] = None


class CustomerSummary(Customer):
    order_count: int
    revenue_ht: float
    ticket_count: int


class CustomerPage(BaseModel):
    items: list[CustomerSummary]
    total: int
    page: int
    page_size: int


# ---------- Commandes ----------
class OrderItem(BaseModel):
    product_id: int
    product_name: str
    category: str
    quantity: int
    unit_price_ht: float
    subtotal_ht: float


class Order(BaseModel):
    id: int
    order_number: str
    customer_id: int
    status: str
    total_ht: float
    total_ttc: float
    created_at: str
    items: list[OrderItem] = []


class AdminOrder(Order):
    company_name: str
    contact_name: str


class OrderPage(BaseModel):
    items: list[AdminOrder]
    total: int
    page: int
    page_size: int


class CartLine(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=500)


class CreateOrderRequest(BaseModel):
    customer_id: int
    items: list[CartLine] = Field(min_length=1)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


# ---------- Tickets ----------
class TicketMessage(BaseModel):
    id: int
    sender_type: Literal["client", "support"]
    content: str
    created_at: str


class TicketSummary(BaseModel):
    id: int
    ticket_number: str
    customer_id: int
    company_name: str
    contact_name: str
    order_id: Optional[int] = None
    order_number: Optional[str] = None
    subject: str
    status: str
    sentiment: Optional[str] = None
    answered: bool = Field(description="Vrai si le dernier message du fil vient du support")
    message_count: int
    created_at: str
    updated_at: str


class Ticket(TicketSummary):
    messages: list[TicketMessage]


class TicketPage(BaseModel):
    items: list[TicketSummary]
    total: int
    page: int
    page_size: int


class CreateTicketRequest(BaseModel):
    customer_id: Optional[int] = Field(default=None, description="Client connecté")
    email: Optional[Email] = Field(default=None, description="À défaut, e-mail d'un compte existant")
    order_id: Optional[int] = None
    subject: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=5, max_length=10000)


class TicketReply(BaseModel):
    content: str = Field(min_length=1, max_length=10000)
    status: Optional[TicketStatus] = Field(default=None, description="Nouveau statut à appliquer en même temps (facultatif)")


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class CustomerDetail(Customer):
    orders: list[Order]
    tickets: list[Ticket]
    order_count: int
    revenue_ht: float
