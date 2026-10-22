from flask_restx import Namespace, fields

payment_ns = Namespace("payments", description="Платежи")

payment_request_model = payment_ns.model('PaymentRequest', {
    'payment_method': fields.String(description='Способ оплаты', enum=['card', 'sbol', 'yoomoney'])
})

payment_response_model = payment_ns.model('PaymentResponse', {
    'transaction_id': fields.Integer(description='ID транзакции'),
    'amount': fields.Float(description='Сумма'),
    'payment_url': fields.String(description='Ссылка на оплату'),
    'expires_in': fields.Integer(description='Время жизни ссылки в секундах'),
    'message': fields.String(description='Сообщение')
})

transaction_response_model = payment_ns.model('TransactionResponse', {
    'id': fields.Integer,
    'request_id': fields.Integer,
    'user_id': fields.Integer,
    'expert_id': fields.Integer(allow_null=True),
    'amount': fields.Float,
    'expert_amount': fields.Float(allow_null=True),
    'admin_fee': fields.Float(allow_null=True),
    'transaction_type': fields.String,
    'status': fields.String,
    'payment_method': fields.String(allow_null=True),
    'created_at': fields.String(allow_null=True),
    'paid_at': fields.String(allow_null=True)
})

payment_callback_model = payment_ns.model('PaymentCallback', {
    'payment_id': fields.String,
    'status': fields.String,
    'amount': fields.Float,
    'metadata': fields.Raw(allow_null=True)
})

telegram_payment_request_model = payment_ns.model('TelegramPaymentRequest', {
    'request_id': fields.Integer(required=True, description='ID заявки'),
    'amount_stars': fields.Integer(required=True, description='Количество звезд')
})