from app.core.exceptions import NotFoundError


class ItemNotFoundError(NotFoundError):
    code = "item_not_found"
    message = "Item not found"
