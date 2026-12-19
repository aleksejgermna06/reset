from flask_restx import Namespace, fields

expert_finance_ns = Namespace("expert/finance", description="Финансы эксперта")

expert_balance_response = expert_finance_ns.model('ExpertBalanceResponse', {
    'expert_id': fields.Integer,
    'total_earned': fields.Float,
    'available_balance': fields.Float,
    'pending_balance': fields.Float,
    'updated_at': fields.String(allow_null=True)
})

withdrawal_request_model = expert_finance_ns.model('WithdrawalRequest', {
    'amount': fields.Float(required=True, description='Сумма вывода'),
    'bank_name': fields.String(description='Название банка'),
    'account_number': fields.String(description='Номер счета'),
    'account_holder': fields.String(description='Держатель счета')
})

withdrawal_response_model = expert_finance_ns.model('WithdrawalResponse', {
    'id': fields.Integer,
    'expert_id': fields.Integer,
    'amount': fields.Float,
    'status': fields.String,
    'payment_details': fields.Raw(allow_null=True),
    'created_at': fields.String(allow_null=True),
    'processed_at': fields.String(allow_null=True),
    'rejection_reason': fields.String(allow_null=True)
})

transaction_response_model = expert_finance_ns.model('TransactionResponse', {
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