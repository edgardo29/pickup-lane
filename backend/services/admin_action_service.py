"""Admin audit action workflows."""

import uuid
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import (
    AdminAction,
    AdminFinancialOutcome,
    AdminReviewCase,
    Booking,
    ChatMessage,
    Game,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    HostPublishEntitlement,
    HostPublishFee,
    MoneyIssue,
    Notification,
    Payment,
    PlatformNotice,
    Refund,
    SubPost,
    SubPostChatMessage,
    SubPostPosition,
    SubPostRequest,
    SupportFlag,
    User,
    Venue,
    VenueImage,
    WaitlistEntry,
)
from backend.observability.correlation import (
    get_correlation_id,
    reset_correlation_id,
    resolve_correlation_id,
    set_correlation_id,
)
from backend.schemas.admin_action_schema import AdminActionNoteCreate, AdminActionRead
from backend.services.admin_action_policy import (
    ADMIN_ACTION_TARGET_FIELDS,
    SENSITIVE_FINANCIAL_READ_TARGETS,
    SENSITIVE_READ_LIST_LIMITS,
    TARGET_ADMIN_ACTION_ID,
    TARGET_BOOKING_ID,
    TARGET_CREDIT_USAGE_ID,
    TARGET_FINANCIAL_OUTCOME_ID,
    TARGET_GAME_CREDIT_ID,
    TARGET_GAME_ID,
    TARGET_HOST_PUBLISH_ENTITLEMENT_ID,
    TARGET_HOST_PUBLISH_FEE_ID,
    TARGET_MESSAGE_ID,
    TARGET_MONEY_ISSUE_ID,
    TARGET_NOTIFICATION_ID,
    TARGET_PARTICIPANT_ID,
    TARGET_PAYMENT_ID,
    TARGET_PLATFORM_NOTICE_ID,
    TARGET_REFUND_ID,
    TARGET_REVIEW_CASE_ID,
    TARGET_SUB_CHAT_MESSAGE_ID,
    TARGET_SUB_POST_ID,
    TARGET_SUB_POST_POSITION_ID,
    TARGET_SUB_POST_REQUEST_ID,
    TARGET_SUPPORT_FLAG_ID,
    TARGET_USER_ID,
    TARGET_VENUE_ID,
    TARGET_VENUE_IMAGE_ID,
    TARGET_WAITLIST_ENTRY_ID,
    AdminActionPolicy,
    TargetRule,
    get_admin_action_policy,
)
from backend.services.admin_record_rules import (
    SENSITIVE_NOTE_PATTERNS,
    describe_fields,
    normalize_idempotency_key,
    normalize_metadata_value,
    normalize_optional_text,
)
from backend.services.auth_service import require_active_admin_user
from backend.services.user_service import (
    build_user_conflict_detail,
    get_user_display_name,
)

METADATA_TOP_LEVEL_KEYS_BY_BUILDER: dict[str, frozenset[str] | None] = {
    "audit_note": frozenset({"note_length"}),
    "credit": frozenset({"amount_cents", "credit_reason", "game_credit_id"}),
    "game_cancellation": frozenset(
        {
            "old_game_status",
            "new_game_status",
            "cancellation_source",
            "notified_user_count",
            "notice_ids",
            "cancelled_at",
            "cancelled_booking_count",
            "paid_booking_count",
            "processing_payment_booking_count",
            "uncharged_pending_booking_count",
            "refund_followup_required",
            "payment_refund_created",
            "refund_created_count",
            "refund_approved_count",
            "refund_failed_count",
            "refund_processing_count",
            "refund_missing_charge_count",
            "credit_restored_count",
            "credit_restored_cents",
            "credit_released_count",
            "credit_released_cents",
        }
    ),
    "moderation": frozenset(
        {
            "source",
            "reviewed",
            "before",
            "after",
            "old_status",
            "new_status",
            "removed_by",
            "hidden_by",
            "notice_ids",
            "notice_suppression_reason",
            "closed_request_ids",
            "cancellation_source",
        }
    ),
    "money": frozenset(
        {
            "amount_cents",
            "applied_status",
            "before",
            "currency",
            "after",
            "failure_reason",
            "financial_outcome_id",
            "host_publish_entitlement_id",
            "host_publish_fee_id",
            "manual_review_financial_outcome_id",
            "replacement_financial_outcome_id",
            "resolution_identity",
            "request_identity",
            "prior_attempt_number",
            "new_attempt_number",
            "outcome",
            "refund_reason",
            "refund_status",
            "old_refund_status",
            "new_refund_status",
            "origin_workflow",
            "payment_type",
            "payment_status",
            "old_payment_status",
            "new_payment_status",
            "source",
            "reviewed",
        }
    ),
    "money_issue": frozenset(
        {
            "amount_cents",
            "currency",
            "issue_type",
            "old_issue_type",
            "new_issue_type",
            "old_status",
            "new_status",
            "old_recommended_action_code",
            "new_recommended_action_code",
            "operation_key",
            "origin_workflow",
            "reason_code",
            "retry_kind",
            "failure",
            "refund_status",
            "resolution_reason_code",
            "resolution_external_reference",
            "replacement_financial_outcome_id",
            "source",
            "value_kind",
        }
    ),
    "official_game": frozenset(
        {
            "game",
            "changed_fields",
            "checkout_sensitive_changed_fields",
            "expired_pending_booking_count",
            "before",
            "after",
            "payment_handling",
            "game_price_per_player_cents",
            "booking_total_cents",
            "discount_cents",
            "created_payment",
            "removed_participant_ids",
            "removed_count",
            "payment_refund_created",
            "removal_outcome",
            "refund_created_count",
            "refund_approved_count",
            "refund_failed_count",
            "refund_processing_count",
            "refund_follow_up_required",
            "credit_restored_count",
            "credit_restored_cents",
            "credit_issued_cents",
            "waitlist_advanced_entry_ids",
            "game_change_removal_request_id",
            "relief_choice",
            "host_designation_cleared",
        }
    ),
    "platform_notice": frozenset(
        {
            "audience_type",
            "selected_recipient_count",
            "global_sequence",
            "published_at",
            "title",
            "message_length",
            "cancelled_at",
            "cancellation_reason",
        }
    ),
    "support": frozenset(
        {
            "source",
            "reviewed",
            "before",
            "after",
            "old_status",
            "new_status",
            "status",
        }
    ),
    "review_workflow": frozenset(
        {
            "source",
            "signal_id",
            "note_id",
            "created_case",
            "note_hash",
            "note_length",
            "request_fingerprint",
            "before",
            "after",
            "closure_outcome",
        }
    ),
}

ADMIN_ACTION_OUTCOMES = frozenset({"succeeded", "failed", "pending"})
AUDIT_UNAVAILABLE_DETAIL = "Administrative audit recording is unavailable."


def rollback_audit_session_quietly(db: Session) -> None:
    try:
        db.rollback()
    except Exception:  # noqa: BLE001, S110 - preserve the stable safe audit error.
        pass


def open_audit_session_or_503() -> Session:
    try:
        return SessionLocal()
    except Exception:  # noqa: BLE001 - fail closed on audit infrastructure failure.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=AUDIT_UNAVAILABLE_DETAIL,
        ) from None


TARGET_MODEL_BY_FIELD = {
    TARGET_USER_ID: User,
    TARGET_GAME_ID: Game,
    TARGET_BOOKING_ID: Booking,
    TARGET_PARTICIPANT_ID: GameParticipant,
    TARGET_PAYMENT_ID: Payment,
    TARGET_REFUND_ID: Refund,
    TARGET_GAME_CREDIT_ID: GameCredit,
    TARGET_CREDIT_USAGE_ID: GameCreditUsage,
    TARGET_VENUE_ID: Venue,
    TARGET_VENUE_IMAGE_ID: VenueImage,
    TARGET_MESSAGE_ID: ChatMessage,
    TARGET_SUB_POST_ID: SubPost,
    TARGET_SUB_POST_REQUEST_ID: SubPostRequest,
    TARGET_SUB_POST_POSITION_ID: SubPostPosition,
    TARGET_SUB_CHAT_MESSAGE_ID: SubPostChatMessage,
    TARGET_NOTIFICATION_ID: Notification,
    TARGET_PLATFORM_NOTICE_ID: PlatformNotice,
    TARGET_ADMIN_ACTION_ID: AdminAction,
    TARGET_SUPPORT_FLAG_ID: SupportFlag,
    TARGET_MONEY_ISSUE_ID: MoneyIssue,
    TARGET_REVIEW_CASE_ID: AdminReviewCase,
    TARGET_FINANCIAL_OUTCOME_ID: AdminFinancialOutcome,
    TARGET_HOST_PUBLISH_FEE_ID: HostPublishFee,
    TARGET_HOST_PUBLISH_ENTITLEMENT_ID: HostPublishEntitlement,
    TARGET_WAITLIST_ENTRY_ID: WaitlistEntry,
}

TARGET_NOT_FOUND_DETAIL = {
    TARGET_USER_ID: "Target user not found.",
    TARGET_GAME_ID: "Target game not found.",
    TARGET_BOOKING_ID: "Target booking not found.",
    TARGET_PARTICIPANT_ID: "Target participant not found.",
    TARGET_PAYMENT_ID: "Target payment not found.",
    TARGET_REFUND_ID: "Target refund not found.",
    TARGET_GAME_CREDIT_ID: "Target game credit not found.",
    TARGET_CREDIT_USAGE_ID: "Target credit usage not found.",
    TARGET_VENUE_ID: "Target venue not found.",
    TARGET_VENUE_IMAGE_ID: "Target venue image not found.",
    TARGET_MESSAGE_ID: "Target message not found.",
    TARGET_SUB_POST_ID: "Target Need a Sub post not found.",
    TARGET_SUB_POST_REQUEST_ID: "Target Need a Sub request not found.",
    TARGET_SUB_POST_POSITION_ID: "Target Need a Sub position not found.",
    TARGET_SUB_CHAT_MESSAGE_ID: "Target Need a Sub chat message not found.",
    TARGET_NOTIFICATION_ID: "Target notification not found.",
    TARGET_PLATFORM_NOTICE_ID: "Target platform notice not found.",
    TARGET_ADMIN_ACTION_ID: "Target admin action not found.",
    TARGET_SUPPORT_FLAG_ID: "Target support flag not found.",
    TARGET_MONEY_ISSUE_ID: "Target money issue not found.",
    TARGET_REVIEW_CASE_ID: "Target review case not found.",
    TARGET_FINANCIAL_OUTCOME_ID: "Target financial outcome not found.",
    TARGET_HOST_PUBLISH_FEE_ID: "Target host publish fee not found.",
    TARGET_HOST_PUBLISH_ENTITLEMENT_ID: "Target publish entitlement not found.",
    TARGET_WAITLIST_ENTRY_ID: "Target waitlist entry not found.",
}


def build_admin_action_conflict_detail(exc: IntegrityError) -> str:
    error_text = str(exc.orig)

    if "ck_admin_actions_action_type" in error_text:
        return "action_type is not supported."

    if "ck_admin_actions_target_required" in error_text:
        return "At least one target field must be provided."

    if "uq_admin_actions_audit_note_idempotency" in error_text:
        return "Audit note with this idempotency key already exists."

    if "uq_admin_actions_create_financial_outcome_idempotency" in error_text:
        return "Financial outcome with this idempotency key already exists."

    if "uq_admin_actions_review_case_idempotency" in error_text:
        return "Review case action with this idempotency key already exists."

    if "uq_admin_actions_community_game_enforcement_idempotency" in error_text:
        return "Community game action with this idempotency key already exists."

    if "uq_admin_actions_need_sub_enforcement_idempotency" in error_text:
        return "Need a Sub action with this idempotency key already exists."

    if "uq_admin_actions_money_issue_idempotency" in error_text:
        return "Money issue action with this idempotency key already exists."

    if "uq_admin_actions_reconcile_refund_idempotency" in error_text:
        return "Refund reconciliation with this idempotency key already exists."

    if "uq_admin_actions_update_refund_idempotency" in error_text:
        return "Refund update with this idempotency key already exists."

    return build_user_conflict_detail(exc)


def integrity_error_matches_constraint(
    exc: IntegrityError,
    expected_constraint_name: str,
) -> bool:
    """Return whether PostgreSQL identified one exact expected constraint."""
    diagnostic = getattr(exc.orig, "diag", None)
    return getattr(diagnostic, "constraint_name", None) == expected_constraint_name


def integrity_error_matches_table(
    exc: IntegrityError,
    expected_table_name: str,
) -> bool:
    """Return whether PostgreSQL identified one exact table for the failure."""
    diagnostic = getattr(exc.orig, "diag", None)
    return getattr(diagnostic, "table_name", None) == expected_table_name


def unsupported_action_type_response() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="action_type is not supported.",
    )


def get_policy_or_400(action_type: str) -> AdminActionPolicy:
    policy = get_admin_action_policy(action_type)
    if policy is None:
        raise unsupported_action_type_response()
    return policy


def provided_target_fields(action_data: dict[str, Any]) -> set[str]:
    return {
        field_name
        for field_name in ADMIN_ACTION_TARGET_FIELDS
        if action_data.get(field_name) is not None
    }


def validate_required_rule(
    action_type: str, rule: TargetRule, data: dict[str, Any]
) -> None:
    if rule.all_of:
        missing_fields = [
            field_name for field_name in rule.all_of if data.get(field_name) is None
        ]
        if missing_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"{action_type} requires target field(s): "
                    f"{describe_fields(missing_fields)}."
                ),
            )

    if rule.one_of and not any(
        data.get(field_name) is not None for field_name in rule.one_of
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"{action_type} requires one of target field(s): "
                f"{describe_fields(rule.one_of)}."
            ),
        )


def validate_target_policy(
    policy: AdminActionPolicy,
    action_data: dict[str, Any],
    *,
    client_targets_only: bool,
) -> None:
    allowed_fields = (
        policy.client_allowed_target_fields
        if client_targets_only and policy.client_allowed_target_fields is not None
        else policy.allowed_target_fields
    )
    unexpected_targets = provided_target_fields(action_data) - allowed_fields
    if unexpected_targets:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"{policy.action_type} does not allow target field(s): "
                f"{describe_fields(unexpected_targets)}."
            ),
        )

    for rule in policy.required_target_rules:
        validate_required_rule(policy.action_type, rule, action_data)


def validate_required_reason(policy: AdminActionPolicy, reason: str | None) -> None:
    if policy.requires_reason and not reason:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{policy.action_type} requires a reason.",
        )


def validate_reference_exists(
    db: Session,
    field_name: str,
    record_id: uuid.UUID,
) -> None:
    model = TARGET_MODEL_BY_FIELD.get(field_name)
    if model is None:
        return

    record = db.get(model, record_id)
    if record is None or getattr(record, "deleted_at", None) is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=TARGET_NOT_FOUND_DETAIL[field_name],
        )


def validate_target_references(db: Session, action_data: dict[str, Any]) -> None:
    for field_name in ADMIN_ACTION_TARGET_FIELDS:
        target_id = action_data.get(field_name)
        if target_id is not None:
            validate_reference_exists(db, field_name, target_id)


def validate_sensitive_read_target_references(
    db: Session,
    action_data: dict[str, Any],
    *,
    policy: AdminActionPolicy | None = None,
) -> None:
    """Validate references without hydrating protected target payload columns."""
    for field_name in ADMIN_ACTION_TARGET_FIELDS:
        target_id = action_data.get(field_name)
        model = TARGET_MODEL_BY_FIELD.get(field_name)
        if target_id is None or model is None:
            continue

        selected_columns = [model.id]
        deleted_at = getattr(model, "deleted_at", None)
        if deleted_at is not None:
            selected_columns.append(deleted_at)
        projection = db.execute(
            select(*selected_columns).where(model.id == target_id)
        ).one_or_none()
        deleted_target = (
            deleted_at is not None
            and projection is not None
            and projection._mapping[deleted_at] is not None
        )
        allowed_deleted_user = (
            field_name == TARGET_USER_ID
            and policy is not None
            and policy.allows_deleted_user_target
        )
        if projection is None or (deleted_target and not allowed_deleted_user):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=TARGET_NOT_FOUND_DETAIL[field_name],
            )


def precheck_sensitive_read_target(
    db: Session,
    *,
    target_field: str,
    target_id: uuid.UUID,
    allow_deleted_user: bool = False,
    not_found_detail: str | None = None,
) -> None:
    """Reject a missing target using only its ID and optional deletion marker."""
    model = TARGET_MODEL_BY_FIELD[target_field]
    columns = [model.id]
    deleted_at = getattr(model, "deleted_at", None)
    if deleted_at is not None:
        columns.append(deleted_at)
    row = db.execute(select(*columns).where(model.id == target_id)).one_or_none()
    if row is None or (
        deleted_at is not None
        and row._mapping[deleted_at] is not None
        and not (allow_deleted_user and target_field == TARGET_USER_ID)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=not_found_detail or TARGET_NOT_FOUND_DETAIL[target_field],
        )


def build_action_metadata(
    policy: AdminActionPolicy,
    metadata: dict[str, Any] | None,
) -> dict[str, Any] | None:
    if policy.metadata_builder_key == "none":
        if metadata is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{policy.action_type} does not allow metadata.",
            )
        return None

    if metadata is None:
        return None

    if not isinstance(metadata, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="metadata must be an object.",
        )

    normalized_metadata = normalize_metadata_value(metadata)
    allowed_keys = METADATA_TOP_LEVEL_KEYS_BY_BUILDER.get(policy.metadata_builder_key)
    if allowed_keys is not None:
        unexpected_keys = set(metadata) - allowed_keys
        if unexpected_keys:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"{policy.action_type} metadata does not allow field(s): "
                    f"{describe_fields(unexpected_keys)}."
                ),
            )

    return normalized_metadata


def validate_note_text(note: str) -> str:
    normalized_note = normalize_optional_text(note, "note")
    if normalized_note is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="note is required.",
        )

    lower_note = normalized_note.lower()
    if any(pattern in lower_note for pattern in SENSITIVE_NOTE_PATTERNS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="note appears to contain sensitive data.",
        )

    return normalized_note


def build_admin_action_instance(
    *,
    admin_user_id: uuid.UUID,
    policy: AdminActionPolicy,
    action_data: dict[str, Any],
    outcome: str,
    correlation_id: uuid.UUID | None = None,
) -> AdminAction:
    if outcome not in ADMIN_ACTION_OUTCOMES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="outcome is not supported.",
        )
    normalized_reason = normalize_optional_text(action_data.get("reason"), "reason")
    validate_required_reason(policy, normalized_reason)
    metadata = build_action_metadata(policy, action_data.get("metadata"))
    admin_action_data = {
        "id": uuid.uuid4(),
        "admin_user_id": admin_user_id,
        "action_type": policy.action_type,
        "outcome": outcome,
        "correlation_id": correlation_id or current_correlation_uuid(),
        "reason": normalized_reason,
        "metadata_": metadata,
        "idempotency_key": normalize_idempotency_key(
            action_data.get("idempotency_key")
        ),
        **{
            field_name: action_data.get(field_name)
            for field_name in ADMIN_ACTION_TARGET_FIELDS
        },
    }
    return AdminAction(**admin_action_data)


def current_correlation_uuid() -> uuid.UUID:
    correlation_id = get_correlation_id()
    if correlation_id is not None:
        return uuid.UUID(correlation_id)

    correlation_id = resolve_correlation_id()
    token = set_correlation_id(correlation_id)
    try:
        return uuid.UUID(correlation_id)
    finally:
        reset_correlation_id(token)


def record_admin_action(
    db: Session,
    *,
    admin_user_id: uuid.UUID,
    action_type: str,
    outcome: str,
    reason: str | None = None,
    metadata: dict[str, Any] | None = None,
    idempotency_key: str | None = None,
    **targets: uuid.UUID | None,
) -> AdminAction:
    policy = get_policy_or_400(action_type)
    if policy.category == "sensitive_read":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sensitive reads must use the dedicated audit recorder.",
        )
    unknown_targets = set(targets) - set(ADMIN_ACTION_TARGET_FIELDS)
    if unknown_targets:
        raise ValueError(
            f"Unknown admin action target(s): {describe_fields(unknown_targets)}"
        )

    action_data = {
        "action_type": action_type,
        "reason": reason,
        "metadata": metadata,
        "idempotency_key": idempotency_key,
        **{
            field_name: targets.get(field_name)
            for field_name in ADMIN_ACTION_TARGET_FIELDS
        },
    }
    validate_target_policy(policy, action_data, client_targets_only=False)
    admin_action = build_admin_action_instance(
        admin_user_id=admin_user_id,
        policy=policy,
        action_data=action_data,
        outcome=outcome,
    )
    db.add(admin_action)
    return admin_action


def get_admin_action_or_404(db: Session, admin_action_id: uuid.UUID) -> AdminAction:
    admin_action = db.get(AdminAction, admin_action_id)

    if admin_action is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin action not found.",
        )

    return admin_action


def user_can_read_admin_action(user: User, admin_action: AdminAction) -> bool:
    require_active_admin_user(user)
    policy = get_admin_action_policy(admin_action.action_type)
    return policy is not None


def get_admin_action_for_viewer_or_404(
    db: Session,
    admin_action_id: uuid.UUID,
    viewer_user: User,
) -> AdminAction:
    require_active_admin_user(viewer_user)
    admin_action = get_admin_action_or_404(db, admin_action_id)

    if not user_can_read_admin_action(viewer_user, admin_action):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin action not found.",
        )

    return admin_action


def build_copied_note_targets(
    original_action: AdminAction,
    note_policy: AdminActionPolicy,
) -> dict[str, uuid.UUID | None]:
    copied_targets = {
        field_name: getattr(original_action, field_name)
        for field_name in note_policy.server_copied_target_fields
        if field_name != TARGET_ADMIN_ACTION_ID
    }
    copied_targets[TARGET_ADMIN_ACTION_ID] = original_action.id
    return copied_targets


def get_existing_audit_note_by_idempotency_key(
    db: Session,
    *,
    admin_user_id: uuid.UUID,
    target_admin_action_id: uuid.UUID,
    idempotency_key: str,
) -> AdminAction | None:
    return db.scalar(
        select(AdminAction).where(
            AdminAction.action_type == "append_audit_note",
            AdminAction.admin_user_id == admin_user_id,
            AdminAction.target_admin_action_id == target_admin_action_id,
            AdminAction.idempotency_key == idempotency_key,
        )
    )


def append_admin_action_note(
    *,
    authenticated_admin_id: uuid.UUID,
    target_admin_action_id: uuid.UUID,
    payload: AdminActionNoteCreate,
) -> uuid.UUID:
    note_text = validate_note_text(payload.note)
    idempotency_key = normalize_idempotency_key(payload.idempotency_key)
    with open_audit_session_or_503() as db:
        try:
            admin_user = db.get(User, authenticated_admin_id)
            if admin_user is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Admin access required.",
                )
            require_active_admin_user(admin_user)
            original_action = get_admin_action_or_404(db, target_admin_action_id)
            original_policy = get_policy_or_400(original_action.action_type)
            if original_action.action_type == "append_audit_note":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Audit notes cannot target another audit note.",
                )
            if not original_policy.allows_audit_note:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Audit notes are not allowed for this action.",
                )

            if idempotency_key is not None:
                existing_note = get_existing_audit_note_by_idempotency_key(
                    db,
                    admin_user_id=authenticated_admin_id,
                    target_admin_action_id=target_admin_action_id,
                    idempotency_key=idempotency_key,
                )
                if existing_note is not None:
                    if existing_note.reason != note_text:
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail="Audit note idempotency key was reused.",
                        )
                    return existing_note.id

            note_policy = get_policy_or_400("append_audit_note")
            action_data = {
                "action_type": "append_audit_note",
                "reason": note_text,
                "metadata": {"note_length": len(note_text)},
                "idempotency_key": idempotency_key,
                **build_copied_note_targets(original_action, note_policy),
            }
            validate_target_policy(note_policy, action_data, client_targets_only=False)
            admin_action = build_admin_action_instance(
                admin_user_id=authenticated_admin_id,
                policy=note_policy,
                action_data=action_data,
                outcome="succeeded",
            )
            db.add(admin_action)
            db.commit()
            return admin_action.id
        except HTTPException:
            rollback_audit_session_quietly(db)
            raise
        except IntegrityError as exc:
            rollback_audit_session_quietly(db)
            if idempotency_key is not None and integrity_error_matches_constraint(
                exc,
                "uq_admin_actions_audit_note_idempotency",
            ):
                try:
                    existing_note = get_existing_audit_note_by_idempotency_key(
                        db,
                        admin_user_id=authenticated_admin_id,
                        target_admin_action_id=target_admin_action_id,
                        idempotency_key=idempotency_key,
                    )
                except Exception:  # noqa: BLE001 - do not expose audit DB detail.
                    rollback_audit_session_quietly(db)
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail=AUDIT_UNAVAILABLE_DETAIL,
                    ) from None
                if existing_note is not None and existing_note.reason == note_text:
                    return existing_note.id
                if existing_note is not None:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Audit note idempotency key was reused.",
                    ) from None
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=AUDIT_UNAVAILABLE_DETAIL,
            ) from None
        except Exception:  # noqa: BLE001 - fail closed on any audit DB failure.
            rollback_audit_session_quietly(db)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=AUDIT_UNAVAILABLE_DETAIL,
            ) from None


def record_sensitive_admin_read(
    *,
    authenticated_admin_id: uuid.UUID,
    action_type: str,
    reason: str | None = None,
    metadata: dict[str, Any] | None = None,
    **targets: uuid.UUID | None,
) -> uuid.UUID:
    """Durably record an authorized sensitive read before disclosure."""
    correlation_id = current_correlation_uuid()
    with open_audit_session_or_503() as db:
        try:
            admin_user = db.get(User, authenticated_admin_id)
            if admin_user is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Admin access required.",
                )
            require_active_admin_user(admin_user)
            policy = get_policy_or_400(action_type)
            if policy.category != "sensitive_read":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="action_type is not a sensitive-read action.",
                )
            unknown_targets = set(targets) - set(ADMIN_ACTION_TARGET_FIELDS)
            if unknown_targets:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        "Unknown admin action target(s): "
                        f"{describe_fields(unknown_targets)}"
                    ),
                )
            action_data = {
                "action_type": action_type,
                "reason": reason,
                "metadata": metadata,
                "idempotency_key": None,
                **{
                    field_name: targets.get(field_name)
                    for field_name in ADMIN_ACTION_TARGET_FIELDS
                },
            }
            validate_target_policy(policy, action_data, client_targets_only=False)
            validate_sensitive_read_target_references(db, action_data, policy=policy)
            admin_action = build_admin_action_instance(
                admin_user_id=authenticated_admin_id,
                policy=policy,
                action_data=action_data,
                outcome="succeeded",
                correlation_id=correlation_id,
            )
            db.add(admin_action)
            db.flush()
            admin_action_id = admin_action.id
            db.commit()
            return admin_action_id
        except HTTPException:
            rollback_audit_session_quietly(db)
            raise
        except Exception:  # noqa: BLE001 - fail closed on any audit DB failure.
            rollback_audit_session_quietly(db)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=AUDIT_UNAVAILABLE_DETAIL,
            ) from None


def record_financial_sensitive_read(
    *,
    authenticated_admin_id: uuid.UUID,
    action_type: str,
    target_id: uuid.UUID,
) -> uuid.UUID:
    """Keep C-owned policy/race errors private after a public precheck."""
    target_field = SENSITIVE_FINANCIAL_READ_TARGETS.get(action_type)
    if target_field is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=AUDIT_UNAVAILABLE_DETAIL,
        )
    try:
        return record_sensitive_admin_read(
            authenticated_admin_id=authenticated_admin_id,
            action_type=action_type,
            **{target_field: target_id},
        )
    except HTTPException as exc:
        if exc.status_code in (status.HTTP_400_BAD_REQUEST, status.HTTP_404_NOT_FOUND):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=AUDIT_UNAVAILABLE_DETAIL,
            ) from None
        raise


def record_sensitive_admin_read_batch(
    *,
    authenticated_admin_id: uuid.UUID,
    action_type: str,
    target_ids: list[uuid.UUID],
) -> list[uuid.UUID]:
    """Commit one bounded, resource-specific audit row per selected list item."""
    target_field = SENSITIVE_FINANCIAL_READ_TARGETS.get(action_type)
    max_items = SENSITIVE_READ_LIST_LIMITS.get(action_type)
    if (
        target_field is None
        or max_items is None
        or not 1 <= len(target_ids) <= max_items
        or len(set(target_ids)) != len(target_ids)
    ):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=AUDIT_UNAVAILABLE_DETAIL,
        )

    correlation_id = current_correlation_uuid()
    with open_audit_session_or_503() as db:
        try:
            admin_user = db.get(User, authenticated_admin_id)
            if admin_user is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Admin access required.",
                )
            require_active_admin_user(admin_user)
            policy = get_policy_or_400(action_type)
            if policy.category != "sensitive_read":
                raise ValueError("Invalid sensitive-read batch action")

            audit_rows: list[AdminAction] = []
            for target_id in target_ids:
                action_data = {
                    "action_type": action_type,
                    "reason": None,
                    "metadata": None,
                    "idempotency_key": None,
                    target_field: target_id,
                }
                validate_target_policy(policy, action_data, client_targets_only=False)
                validate_sensitive_read_target_references(
                    db, action_data, policy=policy
                )
                row = build_admin_action_instance(
                    admin_user_id=authenticated_admin_id,
                    policy=policy,
                    action_data=action_data,
                    outcome="succeeded",
                    correlation_id=correlation_id,
                )
                db.add(row)
                audit_rows.append(row)
            db.flush()
            row_ids = [row.id for row in audit_rows]
            db.commit()
            return row_ids
        except HTTPException as exc:
            rollback_audit_session_quietly(db)
            if exc.status_code == status.HTTP_403_FORBIDDEN:
                raise
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=AUDIT_UNAVAILABLE_DETAIL,
            ) from None
        except Exception:  # noqa: BLE001 - no partial batch or database detail.
            rollback_audit_session_quietly(db)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=AUDIT_UNAVAILABLE_DETAIL,
            ) from None


def load_frozen_audited_rows(
    db: Session,
    *,
    model: type,
    target_ids: list[uuid.UUID],
) -> list[Any]:
    """Hydrate only the IDs whose read actions have already committed."""
    if not target_ids:
        return []
    records = db.scalars(select(model).where(model.id.in_(target_ids))).all()
    records_by_id = {record.id: record for record in records}
    if len(records_by_id) != len(target_ids):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=AUDIT_UNAVAILABLE_DETAIL,
        )
    return [records_by_id[target_id] for target_id in target_ids]


def list_admin_actions(
    db: Session,
    *,
    viewer_user: User,
    admin_user_id: uuid.UUID | None = None,
    action_type: str | None = None,
    target_filters: dict[str, uuid.UUID | None] | None = None,
    limit: int | None = None,
) -> list[AdminAction]:
    require_active_admin_user(viewer_user)
    statement = select(AdminAction)

    if admin_user_id is not None:
        statement = statement.where(AdminAction.admin_user_id == admin_user_id)

    if action_type is not None:
        get_policy_or_400(action_type)
        statement = statement.where(AdminAction.action_type == action_type)

    for field_name, target_id in (target_filters or {}).items():
        if target_id is not None:
            statement = statement.where(getattr(AdminAction, field_name) == target_id)

    visible_actions: list[AdminAction] = []
    for admin_action in db.scalars(
        statement.order_by(AdminAction.created_at.desc(), AdminAction.id.desc())
    ):
        if user_can_read_admin_action(viewer_user, admin_action):
            visible_actions.append(admin_action)

            if limit is not None and len(visible_actions) >= limit:
                break

    return visible_actions


def build_admin_action_user_lookup(
    db: Session,
    actions: list[AdminAction],
) -> dict[uuid.UUID, User]:
    user_ids = {action.admin_user_id for action in actions}
    user_ids.update(
        action.target_user_id for action in actions if action.target_user_id is not None
    )

    if not user_ids:
        return {}

    users = db.scalars(select(User).where(User.id.in_(list(user_ids)))).all()
    return {user.id: user for user in users}


def serialize_admin_action_read(
    admin_action: AdminAction,
    *,
    users_by_id: dict[uuid.UUID, User] | None = None,
) -> AdminActionRead:
    users_by_id = users_by_id or {}
    admin_user = users_by_id.get(admin_action.admin_user_id)
    target_user = (
        users_by_id.get(admin_action.target_user_id)
        if admin_action.target_user_id is not None
        else None
    )

    return AdminActionRead.model_validate(admin_action).model_copy(
        update={
            "admin_user_display_name": (
                get_user_display_name(admin_user, fallback="Admin")
                if admin_user is not None
                else None
            ),
            "admin_user_email": admin_user.email if admin_user is not None else None,
            "target_user_display_name": (
                get_user_display_name(target_user, fallback="User")
                if target_user is not None
                else None
            ),
            "target_user_email": target_user.email if target_user is not None else None,
        }
    )


def serialize_admin_action_reads(
    db: Session,
    admin_actions: list[AdminAction],
) -> list[AdminActionRead]:
    users_by_id = build_admin_action_user_lookup(db, admin_actions)
    return [
        serialize_admin_action_read(admin_action, users_by_id=users_by_id)
        for admin_action in admin_actions
    ]
