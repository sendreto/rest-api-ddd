class DomainException(Exception):
    """Base exception for all Domain errors"""
    pass

class EntityNotFoundException(DomainException):
    pass

class UserAlreadyExistsException(DomainException):
    pass

class InvalidCredentialsException(DomainException):
    pass

class MovieAlreadyInWatchlistException(DomainException):
    pass
