from django.apps import AppConfig


class AdminpanelConfig(AppConfig):
    name = 'adminpanel'

    def ready(self):
        from adminpanel.repositories.billing import ensure_billing_indexes

        ensure_billing_indexes()
