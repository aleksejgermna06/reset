from flask_restx import Namespace, fields


admin_finance_ns = Namespace("admin/finance", description="Администрирование финансов")

withdrawal_response_model = admin_finance_ns.model('WithdrawalResponse', {
    'id': fields.Integer,
    'expert_id': fields.Integer,
    'amount': fields.Float,
    'status': fields.String,
    'payment_details': fields.Raw(allow_null=True),
    'created_at': fields.String(allow_null=True),
    'processed_at': fields.String(allow_null=True),
    'rejection_reason': fields.String(allow_null=True)
})

transaction_response_model = admin_finance_ns.model('TransactionResponse', {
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

process_withdrawal_model = admin_finance_ns.model('ProcessWithdrawal', {
    'approve': fields.Boolean(description='Одобрить или отклонить'),
    'rejection_reason': fields.String(description='Причина отклонения')
})