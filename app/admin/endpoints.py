from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource

from app.admin.schemas import (
    admin_ns,
    broadcast_model,
    complaint_update_model,
    disease_model,
    partner_model,
    status_model,
    user_patch_model,
    withdrawal_process_model,
)
from app.admin.service import AdminService
from app.core.role_check import admin_required


def _admin_id() -> int:
    return int(get_jwt_identity())


def _bool_arg(name: str):
    raw = request.args.get(name)
    if raw is None or raw == "":
        return None
    return str(raw).lower() in ("1", "true", "yes")


def _page():
    return request.args.get("page", 1, type=int), request.args.get("per_page", 20, type=int)


def _sort():
    return {"sort": request.args.get("sort") or None, "order": request.args.get("order") or None}


@admin_ns.route("/me")
class AdminMe(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        return AdminService().get_me(_admin_id()), 200


@admin_ns.route("/stats")
class AdminStats(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        return AdminService().get_stats(_admin_id()), 200


@admin_ns.route("/overview")
class AdminOverview(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        return AdminService().get_overview(_admin_id()), 200


@admin_ns.route("/users")
class AdminUsers(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_users(
                _admin_id(),
                q=request.args.get("q"),
                role=request.args.get("role"),
                is_blocked=_bool_arg("is_blocked"),
                is_verified=_bool_arg("is_verified"),
                page=page,
                per_page=per_page,
                **_sort(),
            ),
            200,
        )


@admin_ns.route("/users/<int:user_id>")
class AdminUserDetail(Resource):
    @jwt_required()
    @admin_required
    def get(self, user_id):
        return AdminService().get_user(_admin_id(), user_id), 200

    @jwt_required()
    @admin_required
    @admin_ns.expect(user_patch_model)
    def patch(self, user_id):
        return AdminService().update_user(_admin_id(), user_id, request.get_json() or {}), 200


@admin_ns.route("/requests")
class AdminRequests(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_requests(
                _admin_id(),
                q=request.args.get("q"),
                status=request.args.get("status"),
                payment_status=request.args.get("payment_status"),
                page=page,
                per_page=per_page,
                **_sort(),
            ),
            200,
        )


@admin_ns.route("/requests/<int:request_id>")
class AdminRequestDetail(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(status_model)
    def patch(self, request_id):
        data = request.get_json() or {}
        return (
            AdminService().update_request_status(
                _admin_id(),
                request_id,
                data.get("status"),
                data.get("payment_status"),
            ),
            200,
        )


@admin_ns.route("/diagnoses")
class AdminDiagnoses(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_diagnoses(
                _admin_id(), request.args.get("q"), page, per_page, **_sort()
            ),
            200,
        )


@admin_ns.route("/applications")
class AdminApplications(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_applications(
                _admin_id(),
                request.args.get("status"),
                page,
                per_page,
                q=request.args.get("q"),
                **_sort(),
            ),
            200,
        )


@admin_ns.route("/applications/<int:application_id>")
class AdminApplicationProcess(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(status_model)
    def post(self, application_id):
        data = request.get_json() or {}
        return (
            AdminService().process_application(
                _admin_id(),
                application_id,
                data.get("status"),
                data.get("reason") or data.get("comment"),
            ),
            200,
        )


@admin_ns.route("/complaints")
class AdminComplaints(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_complaints(
                _admin_id(),
                request.args.get("status"),
                page,
                per_page,
                q=request.args.get("q"),
                **_sort(),
            ),
            200,
        )


@admin_ns.route("/complaints/<int:complaint_id>")
class AdminComplaintDetail(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(complaint_update_model)
    def put(self, complaint_id):
        data = request.get_json() or {}
        return (
            AdminService().update_complaint(
                _admin_id(), complaint_id, data.get("status"), data.get("response")
            ),
            200,
        )


@admin_ns.route("/diseases")
class AdminDiseases(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_diseases(
                _admin_id(), request.args.get("q"), page, per_page, **_sort()
            ),
            200,
        )

    @jwt_required()
    @admin_required
    @admin_ns.expect(disease_model)
    def post(self):
        return AdminService().create_disease(_admin_id(), request.get_json() or {}), 201


@admin_ns.route("/diseases/<int:disease_id>")
class AdminDiseaseDetail(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(disease_model)
    def put(self, disease_id):
        return AdminService().update_disease(_admin_id(), disease_id, request.get_json() or {}), 200

    @jwt_required()
    @admin_required
    def delete(self, disease_id):
        return AdminService().delete_disease(_admin_id(), disease_id), 200


@admin_ns.route("/partners")
class AdminPartners(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_partners(
                _admin_id(),
                request.args.get("q"),
                page,
                per_page,
                is_active=_bool_arg("is_active"),
                **_sort(),
            ),
            200,
        )

    @jwt_required()
    @admin_required
    @admin_ns.expect(partner_model)
    def post(self):
        return AdminService().save_partner(_admin_id(), request.get_json() or {}), 201


@admin_ns.route("/partners/<int:partner_id>")
class AdminPartnerDetail(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(partner_model)
    def put(self, partner_id):
        return AdminService().save_partner(_admin_id(), request.get_json() or {}, partner_id), 200


@admin_ns.route("/referrals")
class AdminReferrals(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_referrals(
                _admin_id(), page, per_page, q=request.args.get("q"), **_sort()
            ),
            200,
        )


@admin_ns.route("/ml-examples")
class AdminMlExamples(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_ml_examples(
                _admin_id(),
                _bool_arg("corrected"),
                page,
                per_page,
                q=request.args.get("q"),
                trained=_bool_arg("trained"),
                **_sort(),
            ),
            200,
        )


@admin_ns.route("/ml/status")
class AdminMlStatus(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        return AdminService().get_ml_status(_admin_id()), 200


@admin_ns.route("/ml/retrain")
class AdminMlRetrain(Resource):
    @jwt_required()
    @admin_required
    def post(self):
        return AdminService().retrain_ml(_admin_id()), 200


@admin_ns.route("/ratings")
class AdminRatings(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return (
            AdminService().list_ratings(
                _admin_id(),
                page,
                per_page,
                q=request.args.get("q"),
                rating=request.args.get("rating", type=int),
                **_sort(),
            ),
            200,
        )


@admin_ns.route("/finance/<string:kind>")
class AdminFinanceLists(Resource):
    @jwt_required()
    @admin_required
    def get(self, kind):
        if kind not in ("withdrawals", "transactions"):
            return {"message": "Неизвестный раздел финансов"}, 404
        page, per_page = _page()
        return (
            AdminService().list_finance(
                _admin_id(), kind, request.args.get("status"), page, per_page, **_sort()
            ),
            200,
        )


@admin_ns.route("/finance/withdrawals/<int:withdrawal_id>/process")
class AdminWithdrawalProcess(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(withdrawal_process_model)
    def post(self, withdrawal_id):
        data = request.get_json() or {}
        return (
            AdminService().process_withdrawal(
                _admin_id(),
                withdrawal_id,
                bool(data.get("approve", True)),
                data.get("rejection_reason"),
            ),
            200,
        )


@admin_ns.route("/chats")
class AdminChats(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return AdminService().list_chats(_admin_id(), page, per_page), 200


@admin_ns.route("/groups")
class AdminGroups(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return AdminService().list_groups(_admin_id(), page, per_page), 200


@admin_ns.route("/satellite")
class AdminSatellite(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        return AdminService().list_satellite(_admin_id()), 200


@admin_ns.route("/satellite/reports/<int:report_id>")
class AdminSatelliteReport(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(status_model)
    def patch(self, report_id):
        data = request.get_json() or {}
        return AdminService().update_satellite_report(_admin_id(), report_id, data.get("status")), 200


@admin_ns.route("/broadcast")
class AdminBroadcast(Resource):
    @jwt_required()
    @admin_required
    @admin_ns.expect(broadcast_model)
    def post(self):
        data = request.get_json() or {}
        return (
            AdminService().broadcast(
                _admin_id(),
                data.get("audience") or "all",
                data.get("message"),
                data.get("notification_type") or "in_app",
            ),
            200,
        )


@admin_ns.route("/notifications")
class AdminNotifications(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        page, per_page = _page()
        return AdminService().list_notifications(_admin_id(), page, per_page), 200


@admin_ns.route("/system")
class AdminSystem(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        return AdminService().get_system(_admin_id()), 200
