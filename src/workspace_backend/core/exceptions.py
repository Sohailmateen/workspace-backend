class ProductNotFoundError(Exception):
    def __init__(self, message: str = "Product not found"):
        super().__init__(message)
        
class InvalidProductUpdateError(Exception):
    def __init__(self, message: str = "Invalid product update"):
        super().__init__(message)