class BaseIntegration:
    def __init__(self, integration):
        self.integration = integration

    def authenticate(self) -> str:
        raise NotImplementedError

    def send_receipt(self, session, payment_type: str) -> str:
        raise NotImplementedError
