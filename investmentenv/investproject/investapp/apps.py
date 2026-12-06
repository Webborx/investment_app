from django.apps import AppConfig


class InvestappConfig(AppConfig):
    default_autio_field="django.db.models.BigAutofield"
    name = 'investapp'

    def ready(self):
        import investapp.signals
