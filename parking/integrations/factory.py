from .smartpos import SmartPOSIntegration


def get_integrations(parking) -> list:
    result = []
    for pi in parking.integrations.filter(is_active=True):
        if pi.type == 'smartpos':
            result.append(SmartPOSIntegration(pi))
    return result
