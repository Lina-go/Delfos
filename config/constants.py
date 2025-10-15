"""
Application constants and configuration.
All static values are centralized here.
"""

COLUMN_NAMES = {
    'fecha': 'FECHACORTE',
    'tipo_entidad': 'TIPOENTIDAD',
    'codigo_entidad': 'CODIGOENTIDAD',
    'nombre_entidad': 'NOMBREENTIDAD',
    'uca': 'uca',
    'nombre_uca': 'NOMBRE_UNIDAD_DE_CAPTURA',
    'subcuenta': 'subcuenta',
    'descripcion': 'DESCRIPCION',
    'tasa': 'TASA',
    'monto': 'MONTO'
}

UCA_CLASSIFICATION = {
    1: {
        'nombre': 'CDT - Certificados de Depósito a Término',
        'categoria': 'Depósito a Término',
        'producto': 'CDT'
    },
    2: {
        'nombre': 'CDAT - Certificados de Depósito de Ahorro a Término',
        'categoria': 'Depósito a Término',
        'producto': 'CDAT'
    },
    3: {
        'nombre': 'Operaciones del Mercado Monetario',
        'categoria': 'Operación Mercado Monetario',
        'producto': None
    },
    4: {
        'nombre': 'Interbancarios Activos',
        'categoria': 'Operación Mercado Monetario',
        'producto': None
    },
    5: {
        'nombre': 'Repos Pasivos',
        'categoria': 'Operación Mercado Monetario',
        'producto': None
    },
    7: {
        'nombre': 'Depósitos y Cuentas de Ahorro',
        'categoria': 'Depósito a Vista',
        'producto': 'Cuenta de Ahorro'
    }
}

PRODUCT_TYPE_NAMES = {
    'CDT': 'CDT',
    'CDAT': 'CDAT',
    'Cuenta de Ahorro': 'CUENTAS DE AHORRO',
    'Mercado Monetario': 'OPERACIONES DEL MERCADO MONETARIO',
    'Interbancarios Activos': 'INTERBANCARIOS ACTIVOS',
    'Repos Pasivos': 'COMPROMISOS DE TRANSFERENCIA EN OPERACIONES REPO PASIVOS'
}

UCA_TO_PRODUCT_TYPE = {
    1: 'CDT',
    2: 'CDAT',
    3: 'Mercado Monetario',
    4: 'Interbancarios Activos',
    5: 'Repos Pasivos',
    7: 'Cuenta de Ahorro'
}

SIGHT_DEPOSIT_MAPPING = {
    'SALDO EN CUENTAS DE AHORRO AFC EN PESOS': 'AFC EN PESOS',
    'SALDO EN CUENTAS DE AHORRO ESPECIAL EN PESOS': 'AHORROS ESPECIAL EN PESOS',
    'SALDO EN CERTIFICADOS DE AHORRO DE VALOR REAL (CAVR)': 'CERTIFICADOS DE AHORRO DE VALOR REAL (CAVR)',
    'SALDO EN DEPOSITOS DE AHORRO ACTIVOS E.OFICIALES Y PUBLICAS': 'DEPOSITOS ENTIDADES OFICIALES Y PUBLICAS',
    'SALDO EN DEPOSITOS DE AHORRO INACTIVOS Y ABANDONADOS E.OFICIALES': 'DEPOSITOS ENTIDADES OFICIALES Y PUBLICAS',
    'SALDO EN DEPOSITOS DE AHORRO ACTIVOS PERSONA JURIDICA': 'DEPOSITOS PERSONA JURIDICA',
    'SALDO EN DEPOSITOS DE AHORRO INACTIVOS Y ABANDONADOS PERSONA JURIDICA': 'DEPOSITOS PERSONA JURIDICA',
    'SALDO EN DEPOSITOS DE AHORRO ACTIVOS PERSONA NATURAL': 'DEPOSITOS PERSONA NATURAL',
    'SALDO EN DEPOSITOS DE AHORRO INACTIVOS Y ABANDONADOS PERSONA NATURAL': 'DEPOSITOS PERSONA NATURAL'
}

TIPO_ENTIDAD_NAMES = {
    1: 'Establecimientos Bancarios',
    2: 'Corporaciones Financieras',
    4: 'Compañías de Financiamiento',
    22: 'Instituciones Oficiales Especiales - IOE\'s',
    32: 'Cooperativas de carácter Financiero'
}

DATE_FORMAT = '%d/%m/%Y'
DATA_FILE_PATH = 'data/Tasas_de_interés_de_captación_y_operaciones_del_mercado_monetario._20251014.csv'