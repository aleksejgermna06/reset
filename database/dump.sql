--
-- PostgreSQL database dump
--

\restrict KC5xkd8cVL0iHeZ58L5vffuxrO4gaZr7dk4tw2M4gOIQZetr8ebHwTgtdvpQFK0

-- Dumped from database version 15.19
-- Dumped by pg_dump version 15.19

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.withdrawal_requests DROP CONSTRAINT IF EXISTS withdrawal_requests_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.user_warnings DROP CONSTRAINT IF EXISTS user_warnings_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.user_warnings DROP CONSTRAINT IF EXISTS user_warnings_moderator_id_fkey;
ALTER TABLE IF EXISTS ONLY public.user_settings DROP CONSTRAINT IF EXISTS user_settings_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.treatment_histories DROP CONSTRAINT IF EXISTS treatment_histories_tracker_id_fkey;
ALTER TABLE IF EXISTS ONLY public.treatment_histories DROP CONSTRAINT IF EXISTS treatment_histories_diagnosis_id_fkey;
ALTER TABLE IF EXISTS ONLY public.treatment_histories DROP CONSTRAINT IF EXISTS treatment_histories_client_id_fkey;
ALTER TABLE IF EXISTS ONLY public.transactions DROP CONSTRAINT IF EXISTS transactions_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.transactions DROP CONSTRAINT IF EXISTS transactions_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.telegram_integrations DROP CONSTRAINT IF EXISTS telegram_integrations_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_weather DROP CONSTRAINT IF EXISTS satellite_weather_field_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_scans DROP CONSTRAINT IF EXISTS satellite_scans_field_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_reports DROP CONSTRAINT IF EXISTS satellite_reports_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_reports DROP CONSTRAINT IF EXISTS satellite_reports_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_reports DROP CONSTRAINT IF EXISTS satellite_reports_field_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_reports DROP CONSTRAINT IF EXISTS satellite_reports_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.satellite_fields DROP CONSTRAINT IF EXISTS satellite_fields_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.requests DROP CONSTRAINT IF EXISTS requests_client_id_fkey;
ALTER TABLE IF EXISTS ONLY public.request_photos DROP CONSTRAINT IF EXISTS request_photos_diagnostic_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.referral_profiles DROP CONSTRAINT IF EXISTS referral_profiles_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.referral_profiles DROP CONSTRAINT IF EXISTS referral_profiles_referrer_id_fkey;
ALTER TABLE IF EXISTS ONLY public.referral_clicks DROP CONSTRAINT IF EXISTS referral_clicks_referrer_id_fkey;
ALTER TABLE IF EXISTS ONLY public.referral_clicks DROP CONSTRAINT IF EXISTS referral_clicks_converted_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.recovery_trackers DROP CONSTRAINT IF EXISTS recovery_trackers_diagnosis_id_fkey;
ALTER TABLE IF EXISTS ONLY public.recovery_trackers DROP CONSTRAINT IF EXISTS recovery_trackers_client_id_fkey;
ALTER TABLE IF EXISTS ONLY public.recommendation_feedback DROP CONSTRAINT IF EXISTS recommendation_feedback_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.rate_limit_logs DROP CONSTRAINT IF EXISTS rate_limit_logs_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.notifications DROP CONSTRAINT IF EXISTS notifications_to_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.notifications DROP CONSTRAINT IF EXISTS notifications_from_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.moderation_rules DROP CONSTRAINT IF EXISTS moderation_rules_created_by_fkey;
ALTER TABLE IF EXISTS ONLY public.moderation_logs DROP CONSTRAINT IF EXISTS moderation_logs_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.moderation_logs DROP CONSTRAINT IF EXISTS moderation_logs_rule_id_fkey;
ALTER TABLE IF EXISTS ONLY public.moderation_logs DROP CONSTRAINT IF EXISTS moderation_logs_moderator_id_fkey;
ALTER TABLE IF EXISTS ONLY public.ml_training_examples DROP CONSTRAINT IF EXISTS ml_training_examples_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.ml_training_examples DROP CONSTRAINT IF EXISTS ml_training_examples_photo_id_fkey;
ALTER TABLE IF EXISTS ONLY public.ml_training_examples DROP CONSTRAINT IF EXISTS ml_training_examples_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.ml_training_examples DROP CONSTRAINT IF EXISTS ml_training_examples_diagnosis_id_fkey;
ALTER TABLE IF EXISTS ONLY public.messages DROP CONSTRAINT IF EXISTS messages_sender_id_fkey;
ALTER TABLE IF EXISTS ONLY public.messages DROP CONSTRAINT IF EXISTS messages_room_id_fkey;
ALTER TABLE IF EXISTS ONLY public.financial_transactions DROP CONSTRAINT IF EXISTS financial_transactions_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.financial_transactions DROP CONSTRAINT IF EXISTS financial_transactions_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.financial_transactions DROP CONSTRAINT IF EXISTS financial_transactions_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_responses DROP CONSTRAINT IF EXISTS expert_responses_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_responses DROP CONSTRAINT IF EXISTS expert_responses_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_ratings DROP CONSTRAINT IF EXISTS expert_ratings_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_ratings DROP CONSTRAINT IF EXISTS expert_ratings_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_ratings DROP CONSTRAINT IF EXISTS expert_ratings_client_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_balances DROP CONSTRAINT IF EXISTS expert_balances_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_applications DROP CONSTRAINT IF EXISTS expert_applications_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.expert_applications DROP CONSTRAINT IF EXISTS expert_applications_admin_id_fkey;
ALTER TABLE IF EXISTS ONLY public.diagnoses DROP CONSTRAINT IF EXISTS diagnoses_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.diagnoses DROP CONSTRAINT IF EXISTS diagnoses_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.crdt_operations DROP CONSTRAINT IF EXISTS crdt_operations_document_id_fkey;
ALTER TABLE IF EXISTS ONLY public.crdt_documents DROP CONSTRAINT IF EXISTS crdt_documents_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.crdt_documents DROP CONSTRAINT IF EXISTS crdt_documents_owner_id_fkey;
ALTER TABLE IF EXISTS ONLY public.complaints DROP CONSTRAINT IF EXISTS complaints_user_id_fkey;
ALTER TABLE IF EXISTS ONLY public.complaints DROP CONSTRAINT IF EXISTS complaints_resolved_by_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_rooms DROP CONSTRAINT IF EXISTS chat_rooms_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_rooms DROP CONSTRAINT IF EXISTS chat_rooms_last_message_sender_id_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_rooms DROP CONSTRAINT IF EXISTS chat_rooms_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_rooms DROP CONSTRAINT IF EXISTS chat_rooms_client_id_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_groups DROP CONSTRAINT IF EXISTS chat_groups_request_id_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_groups DROP CONSTRAINT IF EXISTS chat_groups_expert_id_fkey;
ALTER TABLE IF EXISTS ONLY public.chat_groups DROP CONSTRAINT IF EXISTS chat_groups_client_id_fkey;
ALTER TABLE IF EXISTS ONLY public.bonus_transactions DROP CONSTRAINT IF EXISTS bonus_transactions_user_id_fkey;
DROP INDEX IF EXISTS public.ix_users_username;
DROP INDEX IF EXISTS public.ix_users_email;
DROP INDEX IF EXISTS public.ix_treatment_histories_tracker_id;
DROP INDEX IF EXISTS public.ix_treatment_histories_diagnosis_id;
DROP INDEX IF EXISTS public.ix_treatment_histories_client_id;
DROP INDEX IF EXISTS public.ix_treatment_checklists_species;
DROP INDEX IF EXISTS public.ix_treatment_checklists_disease_label;
DROP INDEX IF EXISTS public.ix_transactions_type;
DROP INDEX IF EXISTS public.ix_transactions_status;
DROP INDEX IF EXISTS public.ix_transactions_expert_id;
DROP INDEX IF EXISTS public.ix_satellite_reports_request_id;
DROP INDEX IF EXISTS public.ix_requests_status;
DROP INDEX IF EXISTS public.ix_requests_payment_status;
DROP INDEX IF EXISTS public.ix_requests_client_id;
DROP INDEX IF EXISTS public.ix_request_photos_s3_url;
DROP INDEX IF EXISTS public.ix_request_photos_ml_status;
DROP INDEX IF EXISTS public.ix_request_photos_is_main;
DROP INDEX IF EXISTS public.ix_request_photos_diagnostic_request_id;
DROP INDEX IF EXISTS public.ix_referral_profiles_referral_code;
DROP INDEX IF EXISTS public.ix_recovery_trackers_status;
DROP INDEX IF EXISTS public.ix_recovery_trackers_diagnosis_id;
DROP INDEX IF EXISTS public.ix_recovery_trackers_client_id;
DROP INDEX IF EXISTS public.ix_recommendation_interactions_user_id;
DROP INDEX IF EXISTS public.ix_recommendation_interactions_item_type;
DROP INDEX IF EXISTS public.ix_recommendation_interactions_item_id;
DROP INDEX IF EXISTS public.ix_recommendation_interactions_event_time;
DROP INDEX IF EXISTS public.ix_recommendation_impressions_user_id;
DROP INDEX IF EXISTS public.ix_recommendation_impressions_session_id;
DROP INDEX IF EXISTS public.ix_recommendation_impressions_request_id;
DROP INDEX IF EXISTS public.ix_recommendation_impressions_ab_variant;
DROP INDEX IF EXISTS public.ix_recommendation_feedback_session_id;
DROP INDEX IF EXISTS public.ix_recommendation_feedback_request_id;
DROP INDEX IF EXISTS public.ix_recommendation_feedback_item_type;
DROP INDEX IF EXISTS public.ix_recommendation_feedback_ab_variant;
DROP INDEX IF EXISTS public.ix_rate_limit_logs_timestamp;
DROP INDEX IF EXISTS public.ix_partner_plants_species;
DROP INDEX IF EXISTS public.ix_partner_plants_slug;
DROP INDEX IF EXISTS public.ix_partner_plants_ml_class_label;
DROP INDEX IF EXISTS public.ix_partner_plants_disease_label;
DROP INDEX IF EXISTS public.ix_notifications_to_user_id;
DROP INDEX IF EXISTS public.ix_notifications_notification_type;
DROP INDEX IF EXISTS public.ix_notifications_is_read;
DROP INDEX IF EXISTS public.ix_ml_training_examples_was_corrected;
DROP INDEX IF EXISTS public.ix_ml_training_examples_trained_at;
DROP INDEX IF EXISTS public.ix_ml_training_examples_request_id;
DROP INDEX IF EXISTS public.ix_ml_training_examples_photo_id;
DROP INDEX IF EXISTS public.ix_ml_training_examples_expert_label;
DROP INDEX IF EXISTS public.ix_ml_training_examples_expert_id;
DROP INDEX IF EXISTS public.ix_ml_training_examples_diagnosis_id;
DROP INDEX IF EXISTS public.ix_ml_training_examples_ai_top_prediction;
DROP INDEX IF EXISTS public.ix_messages_created_at;
DROP INDEX IF EXISTS public.ix_idempotency_keys_expires_at;
DROP INDEX IF EXISTS public.ix_idempotency_keys_created_at;
DROP INDEX IF EXISTS public.ix_expert_ratings_expert_id;
DROP INDEX IF EXISTS public.ix_diagnoses_expert_id;
DROP INDEX IF EXISTS public.ix_crdt_ops_doc_lamport;
DROP INDEX IF EXISTS public.ix_crdt_operations_document_id;
DROP INDEX IF EXISTS public.ix_crdt_operations_actor_id;
DROP INDEX IF EXISTS public.ix_crdt_documents_scope_key;
DROP INDEX IF EXISTS public.ix_crdt_documents_request_id;
DROP INDEX IF EXISTS public.ix_crdt_documents_owner_id;
DROP INDEX IF EXISTS public.ix_crdt_documents_doc_type;
DROP INDEX IF EXISTS public.ix_complaints_status;
DROP INDEX IF EXISTS public.idx_messages_sender;
DROP INDEX IF EXISTS public.idx_messages_room_created;
DROP INDEX IF EXISTS public.idx_messages_room;
DROP INDEX IF EXISTS public.idx_messages_created;
DROP INDEX IF EXISTS public.idx_chat_rooms_updated;
DROP INDEX IF EXISTS public.idx_chat_rooms_status;
DROP INDEX IF EXISTS public.idx_chat_rooms_request;
DROP INDEX IF EXISTS public.idx_chat_rooms_expert;
DROP INDEX IF EXISTS public.idx_chat_rooms_client;
ALTER TABLE IF EXISTS ONLY public.withdrawal_requests DROP CONSTRAINT IF EXISTS withdrawal_requests_pkey;
ALTER TABLE IF EXISTS ONLY public.webhook_events DROP CONSTRAINT IF EXISTS webhook_events_pkey;
ALTER TABLE IF EXISTS ONLY public.users DROP CONSTRAINT IF EXISTS users_pkey;
ALTER TABLE IF EXISTS ONLY public.user_warnings DROP CONSTRAINT IF EXISTS user_warnings_pkey;
ALTER TABLE IF EXISTS ONLY public.user_settings DROP CONSTRAINT IF EXISTS user_settings_user_id_key;
ALTER TABLE IF EXISTS ONLY public.user_settings DROP CONSTRAINT IF EXISTS user_settings_pkey;
ALTER TABLE IF EXISTS ONLY public.crdt_operations DROP CONSTRAINT IF EXISTS uq_crdt_op_replica;
ALTER TABLE IF EXISTS ONLY public.crdt_documents DROP CONSTRAINT IF EXISTS uq_crdt_doc_type_scope;
ALTER TABLE IF EXISTS ONLY public.treatment_histories DROP CONSTRAINT IF EXISTS treatment_histories_pkey;
ALTER TABLE IF EXISTS ONLY public.treatment_checklists DROP CONSTRAINT IF EXISTS treatment_checklists_pkey;
ALTER TABLE IF EXISTS ONLY public.transactions DROP CONSTRAINT IF EXISTS transactions_pkey;
ALTER TABLE IF EXISTS ONLY public.telegram_integrations DROP CONSTRAINT IF EXISTS telegram_integrations_user_id_key;
ALTER TABLE IF EXISTS ONLY public.telegram_integrations DROP CONSTRAINT IF EXISTS telegram_integrations_pkey;
ALTER TABLE IF EXISTS ONLY public.telegram_integrations DROP CONSTRAINT IF EXISTS telegram_integrations_chat_id_key;
ALTER TABLE IF EXISTS ONLY public.satellite_weather DROP CONSTRAINT IF EXISTS satellite_weather_pkey;
ALTER TABLE IF EXISTS ONLY public.satellite_scans DROP CONSTRAINT IF EXISTS satellite_scans_pkey;
ALTER TABLE IF EXISTS ONLY public.satellite_reports DROP CONSTRAINT IF EXISTS satellite_reports_pkey;
ALTER TABLE IF EXISTS ONLY public.satellite_fields DROP CONSTRAINT IF EXISTS satellite_fields_pkey;
ALTER TABLE IF EXISTS ONLY public.requests DROP CONSTRAINT IF EXISTS requests_pkey;
ALTER TABLE IF EXISTS ONLY public.request_photos DROP CONSTRAINT IF EXISTS request_photos_pkey;
ALTER TABLE IF EXISTS ONLY public.referral_profiles DROP CONSTRAINT IF EXISTS referral_profiles_user_id_key;
ALTER TABLE IF EXISTS ONLY public.referral_profiles DROP CONSTRAINT IF EXISTS referral_profiles_pkey;
ALTER TABLE IF EXISTS ONLY public.referral_clicks DROP CONSTRAINT IF EXISTS referral_clicks_pkey;
ALTER TABLE IF EXISTS ONLY public.recovery_trackers DROP CONSTRAINT IF EXISTS recovery_trackers_pkey;
ALTER TABLE IF EXISTS ONLY public.recommendation_interactions DROP CONSTRAINT IF EXISTS recommendation_interactions_pkey;
ALTER TABLE IF EXISTS ONLY public.recommendation_impressions DROP CONSTRAINT IF EXISTS recommendation_impressions_pkey;
ALTER TABLE IF EXISTS ONLY public.recommendation_feedback DROP CONSTRAINT IF EXISTS recommendation_feedback_pkey;
ALTER TABLE IF EXISTS ONLY public.rate_limit_logs DROP CONSTRAINT IF EXISTS rate_limit_logs_pkey;
ALTER TABLE IF EXISTS ONLY public.partner_plants DROP CONSTRAINT IF EXISTS partner_plants_pkey;
ALTER TABLE IF EXISTS ONLY public.notifications DROP CONSTRAINT IF EXISTS notifications_pkey;
ALTER TABLE IF EXISTS ONLY public.moderation_rules DROP CONSTRAINT IF EXISTS moderation_rules_pkey;
ALTER TABLE IF EXISTS ONLY public.moderation_logs DROP CONSTRAINT IF EXISTS moderation_logs_pkey;
ALTER TABLE IF EXISTS ONLY public.ml_training_examples DROP CONSTRAINT IF EXISTS ml_training_examples_pkey;
ALTER TABLE IF EXISTS ONLY public.messages DROP CONSTRAINT IF EXISTS messages_pkey;
ALTER TABLE IF EXISTS ONLY public.idempotency_keys DROP CONSTRAINT IF EXISTS idempotency_keys_pkey;
ALTER TABLE IF EXISTS ONLY public.financial_transactions DROP CONSTRAINT IF EXISTS financial_transactions_pkey;
ALTER TABLE IF EXISTS ONLY public.expert_responses DROP CONSTRAINT IF EXISTS expert_responses_pkey;
ALTER TABLE IF EXISTS ONLY public.expert_ratings DROP CONSTRAINT IF EXISTS expert_ratings_request_id_key;
ALTER TABLE IF EXISTS ONLY public.expert_ratings DROP CONSTRAINT IF EXISTS expert_ratings_pkey;
ALTER TABLE IF EXISTS ONLY public.expert_balances DROP CONSTRAINT IF EXISTS expert_balances_pkey;
ALTER TABLE IF EXISTS ONLY public.expert_balances DROP CONSTRAINT IF EXISTS expert_balances_expert_id_key;
ALTER TABLE IF EXISTS ONLY public.expert_applications DROP CONSTRAINT IF EXISTS expert_applications_pkey;
ALTER TABLE IF EXISTS ONLY public.directory_diseases DROP CONSTRAINT IF EXISTS directory_diseases_pkey;
ALTER TABLE IF EXISTS ONLY public.directory_diseases DROP CONSTRAINT IF EXISTS directory_diseases_name_key;
ALTER TABLE IF EXISTS ONLY public.diagnoses DROP CONSTRAINT IF EXISTS diagnoses_request_id_key;
ALTER TABLE IF EXISTS ONLY public.diagnoses DROP CONSTRAINT IF EXISTS diagnoses_qr_token_key;
ALTER TABLE IF EXISTS ONLY public.diagnoses DROP CONSTRAINT IF EXISTS diagnoses_pkey;
ALTER TABLE IF EXISTS ONLY public.crdt_operations DROP CONSTRAINT IF EXISTS crdt_operations_pkey;
ALTER TABLE IF EXISTS ONLY public.crdt_documents DROP CONSTRAINT IF EXISTS crdt_documents_pkey;
ALTER TABLE IF EXISTS ONLY public.complaints DROP CONSTRAINT IF EXISTS complaints_pkey;
ALTER TABLE IF EXISTS ONLY public.chat_rooms DROP CONSTRAINT IF EXISTS chat_rooms_request_id_key;
ALTER TABLE IF EXISTS ONLY public.chat_rooms DROP CONSTRAINT IF EXISTS chat_rooms_pkey;
ALTER TABLE IF EXISTS ONLY public.chat_groups DROP CONSTRAINT IF EXISTS chat_groups_pkey;
ALTER TABLE IF EXISTS ONLY public.chat_groups DROP CONSTRAINT IF EXISTS chat_groups_group_id_key;
ALTER TABLE IF EXISTS ONLY public.bonus_transactions DROP CONSTRAINT IF EXISTS bonus_transactions_pkey;
ALTER TABLE IF EXISTS public.withdrawal_requests ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.webhook_events ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.users ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.user_warnings ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.user_settings ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.treatment_histories ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.treatment_checklists ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.transactions ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.telegram_integrations ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.satellite_weather ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.satellite_scans ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.satellite_reports ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.satellite_fields ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.requests ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.request_photos ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.referral_profiles ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.referral_clicks ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.recovery_trackers ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.recommendation_interactions ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.recommendation_impressions ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.recommendation_feedback ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.rate_limit_logs ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.partner_plants ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.notifications ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.moderation_rules ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.moderation_logs ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.ml_training_examples ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.messages ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.financial_transactions ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.expert_responses ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.expert_ratings ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.expert_balances ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.expert_applications ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.directory_diseases ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.diagnoses ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.complaints ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.chat_rooms ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.chat_groups ALTER COLUMN id DROP DEFAULT;
ALTER TABLE IF EXISTS public.bonus_transactions ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS public.withdrawal_requests_id_seq;
DROP TABLE IF EXISTS public.withdrawal_requests;
DROP SEQUENCE IF EXISTS public.webhook_events_id_seq;
DROP TABLE IF EXISTS public.webhook_events;
DROP SEQUENCE IF EXISTS public.users_id_seq;
DROP TABLE IF EXISTS public.users;
DROP SEQUENCE IF EXISTS public.user_warnings_id_seq;
DROP TABLE IF EXISTS public.user_warnings;
DROP SEQUENCE IF EXISTS public.user_settings_id_seq;
DROP TABLE IF EXISTS public.user_settings;
DROP SEQUENCE IF EXISTS public.treatment_histories_id_seq;
DROP TABLE IF EXISTS public.treatment_histories;
DROP SEQUENCE IF EXISTS public.treatment_checklists_id_seq;
DROP TABLE IF EXISTS public.treatment_checklists;
DROP SEQUENCE IF EXISTS public.transactions_id_seq;
DROP TABLE IF EXISTS public.transactions;
DROP SEQUENCE IF EXISTS public.telegram_integrations_id_seq;
DROP TABLE IF EXISTS public.telegram_integrations;
DROP SEQUENCE IF EXISTS public.satellite_weather_id_seq;
DROP TABLE IF EXISTS public.satellite_weather;
DROP SEQUENCE IF EXISTS public.satellite_scans_id_seq;
DROP TABLE IF EXISTS public.satellite_scans;
DROP SEQUENCE IF EXISTS public.satellite_reports_id_seq;
DROP TABLE IF EXISTS public.satellite_reports;
DROP SEQUENCE IF EXISTS public.satellite_fields_id_seq;
DROP TABLE IF EXISTS public.satellite_fields;
DROP SEQUENCE IF EXISTS public.requests_id_seq;
DROP TABLE IF EXISTS public.requests;
DROP SEQUENCE IF EXISTS public.request_photos_id_seq;
DROP TABLE IF EXISTS public.request_photos;
DROP SEQUENCE IF EXISTS public.referral_profiles_id_seq;
DROP TABLE IF EXISTS public.referral_profiles;
DROP SEQUENCE IF EXISTS public.referral_clicks_id_seq;
DROP TABLE IF EXISTS public.referral_clicks;
DROP SEQUENCE IF EXISTS public.recovery_trackers_id_seq;
DROP TABLE IF EXISTS public.recovery_trackers;
DROP SEQUENCE IF EXISTS public.recommendation_interactions_id_seq;
DROP TABLE IF EXISTS public.recommendation_interactions;
DROP SEQUENCE IF EXISTS public.recommendation_impressions_id_seq;
DROP TABLE IF EXISTS public.recommendation_impressions;
DROP SEQUENCE IF EXISTS public.recommendation_feedback_id_seq;
DROP TABLE IF EXISTS public.recommendation_feedback;
DROP SEQUENCE IF EXISTS public.rate_limit_logs_id_seq;
DROP TABLE IF EXISTS public.rate_limit_logs;
DROP SEQUENCE IF EXISTS public.partner_plants_id_seq;
DROP TABLE IF EXISTS public.partner_plants;
DROP SEQUENCE IF EXISTS public.notifications_id_seq;
DROP TABLE IF EXISTS public.notifications;
DROP SEQUENCE IF EXISTS public.moderation_rules_id_seq;
DROP TABLE IF EXISTS public.moderation_rules;
DROP SEQUENCE IF EXISTS public.moderation_logs_id_seq;
DROP TABLE IF EXISTS public.moderation_logs;
DROP SEQUENCE IF EXISTS public.ml_training_examples_id_seq;
DROP TABLE IF EXISTS public.ml_training_examples;
DROP SEQUENCE IF EXISTS public.messages_id_seq;
DROP TABLE IF EXISTS public.messages;
DROP TABLE IF EXISTS public.idempotency_keys;
DROP SEQUENCE IF EXISTS public.financial_transactions_id_seq;
DROP TABLE IF EXISTS public.financial_transactions;
DROP SEQUENCE IF EXISTS public.expert_responses_id_seq;
DROP TABLE IF EXISTS public.expert_responses;
DROP SEQUENCE IF EXISTS public.expert_ratings_id_seq;
DROP TABLE IF EXISTS public.expert_ratings;
DROP SEQUENCE IF EXISTS public.expert_balances_id_seq;
DROP TABLE IF EXISTS public.expert_balances;
DROP SEQUENCE IF EXISTS public.expert_applications_id_seq;
DROP TABLE IF EXISTS public.expert_applications;
DROP SEQUENCE IF EXISTS public.directory_diseases_id_seq;
DROP TABLE IF EXISTS public.directory_diseases;
DROP SEQUENCE IF EXISTS public.diagnoses_id_seq;
DROP TABLE IF EXISTS public.diagnoses;
DROP TABLE IF EXISTS public.crdt_operations;
DROP TABLE IF EXISTS public.crdt_documents;
DROP SEQUENCE IF EXISTS public.complaints_id_seq;
DROP TABLE IF EXISTS public.complaints;
DROP SEQUENCE IF EXISTS public.chat_rooms_id_seq;
DROP TABLE IF EXISTS public.chat_rooms;
DROP SEQUENCE IF EXISTS public.chat_groups_id_seq;
DROP TABLE IF EXISTS public.chat_groups;
DROP SEQUENCE IF EXISTS public.bonus_transactions_id_seq;
DROP TABLE IF EXISTS public.bonus_transactions;
DROP TYPE IF EXISTS public.user_role_enum;
DROP TYPE IF EXISTS public.transaction_type_enum;
DROP TYPE IF EXISTS public.transaction_status_enum;
DROP TYPE IF EXISTS public.tracker_status_enum;
DROP TYPE IF EXISTS public.response_status_enum;
DROP TYPE IF EXISTS public.request_status_enum;
DROP TYPE IF EXISTS public.request_photo_ml_status_enum;
DROP TYPE IF EXISTS public.payment_status_enum;
DROP TYPE IF EXISTS public.notification_type_enum;
--
-- Name: notification_type_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.notification_type_enum AS ENUM (
    'in_app',
    'email',
    'push'
);


--
-- Name: payment_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.payment_status_enum AS ENUM (
    'paid',
    'unpaid',
    'refunded'
);


--
-- Name: request_photo_ml_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.request_photo_ml_status_enum AS ENUM (
    'pending',
    'processing',
    'done',
    'failed'
);


--
-- Name: request_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.request_status_enum AS ENUM (
    'new',
    'proposals_received',
    'expert_selected',
    'in_progress',
    'diagnosed',
    'closed',
    'follow_up_needed',
    'completed',
    'open'
);


--
-- Name: response_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.response_status_enum AS ENUM (
    'accepted',
    'approved',
    'declined',
    'completed',
    'pending'
);


--
-- Name: tracker_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.tracker_status_enum AS ENUM (
    'pending',
    'completed',
    'skipped'
);


--
-- Name: transaction_status_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.transaction_status_enum AS ENUM (
    'pending',
    'completed'
);


--
-- Name: transaction_type_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.transaction_type_enum AS ENUM (
    'income',
    'withdrawal',
    'refund'
);


--
-- Name: user_role_enum; Type: TYPE; Schema: public; Owner: -
--

CREATE TYPE public.user_role_enum AS ENUM (
    'client',
    'expert',
    'admin'
);


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: bonus_transactions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.bonus_transactions (
    id integer NOT NULL,
    user_id integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    balance_after numeric(10,2) NOT NULL,
    type character varying(50) NOT NULL,
    status character varying(50),
    description character varying(500),
    reference_id integer,
    extra_data json,
    created_at timestamp without time zone,
    completed_at timestamp without time zone
);


--
-- Name: bonus_transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.bonus_transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: bonus_transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.bonus_transactions_id_seq OWNED BY public.bonus_transactions.id;


--
-- Name: chat_groups; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.chat_groups (
    id integer NOT NULL,
    group_id character varying(100) NOT NULL,
    invite_link character varying(500),
    status character varying(20) NOT NULL,
    request_id integer,
    client_id integer,
    expert_id integer,
    extra_data json,
    created_at timestamp without time zone,
    occupied_at timestamp without time zone,
    closed_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: chat_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.chat_groups_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: chat_groups_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.chat_groups_id_seq OWNED BY public.chat_groups.id;


--
-- Name: chat_rooms; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.chat_rooms (
    id integer NOT NULL,
    request_id integer NOT NULL,
    client_id integer NOT NULL,
    expert_id integer NOT NULL,
    status character varying(20),
    last_message character varying(200),
    last_message_at timestamp without time zone,
    last_message_sender_id integer,
    client_unread integer,
    expert_unread integer,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: chat_rooms_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.chat_rooms_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: chat_rooms_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.chat_rooms_id_seq OWNED BY public.chat_rooms.id;


--
-- Name: complaints; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.complaints (
    id integer NOT NULL,
    user_id integer NOT NULL,
    complaint_type character varying(50) NOT NULL,
    target_id integer,
    text text,
    voice_note_url character varying(500),
    voice_note_duration integer,
    transcription text,
    status character varying(50),
    admin_response text,
    resolved_at timestamp without time zone,
    resolved_by integer,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: complaints_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.complaints_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: complaints_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.complaints_id_seq OWNED BY public.complaints.id;


--
-- Name: crdt_documents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.crdt_documents (
    id character varying(36) NOT NULL,
    doc_type character varying(32) NOT NULL,
    scope_key character varying(128) NOT NULL,
    owner_id integer NOT NULL,
    request_id integer,
    merged_state json NOT NULL,
    version_clock bigint NOT NULL,
    finalized_at timestamp without time zone,
    created_at timestamp without time zone NOT NULL,
    updated_at timestamp without time zone NOT NULL
);


--
-- Name: crdt_operations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.crdt_operations (
    id character varying(36) NOT NULL,
    document_id character varying(36) NOT NULL,
    actor_id integer NOT NULL,
    node_id character varying(64) NOT NULL,
    lamport bigint NOT NULL,
    op_type character varying(16) NOT NULL,
    field_key character varying(128) NOT NULL,
    value text,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: diagnoses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.diagnoses (
    id integer NOT NULL,
    request_id integer NOT NULL,
    expert_id integer NOT NULL,
    qr_token character varying(64),
    plant_name character varying(200),
    diagnosis_text text NOT NULL,
    treatment_text text,
    treatment_plan text,
    prevention text,
    recommendation text,
    created_at timestamp without time zone NOT NULL,
    updated_at timestamp without time zone NOT NULL
);


--
-- Name: diagnoses_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.diagnoses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: diagnoses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.diagnoses_id_seq OWNED BY public.diagnoses.id;


--
-- Name: directory_diseases; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.directory_diseases (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    description text NOT NULL,
    symptoms text NOT NULL,
    treatment_general text NOT NULL
);


--
-- Name: directory_diseases_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.directory_diseases_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: directory_diseases_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.directory_diseases_id_seq OWNED BY public.directory_diseases.id;


--
-- Name: expert_applications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.expert_applications (
    id integer NOT NULL,
    expert_id integer NOT NULL,
    admin_id integer,
    status public.response_status_enum NOT NULL,
    rejection_comment text,
    created_at timestamp without time zone,
    note text
);


--
-- Name: expert_applications_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.expert_applications_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: expert_applications_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.expert_applications_id_seq OWNED BY public.expert_applications.id;


--
-- Name: expert_balances; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.expert_balances (
    id integer NOT NULL,
    expert_id integer NOT NULL,
    total_earned numeric(10,2),
    available_balance numeric(10,2),
    pending_balance numeric(10,2),
    updated_at timestamp without time zone
);


--
-- Name: expert_balances_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.expert_balances_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: expert_balances_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.expert_balances_id_seq OWNED BY public.expert_balances.id;


--
-- Name: expert_ratings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.expert_ratings (
    id integer NOT NULL,
    client_id integer NOT NULL,
    expert_id integer NOT NULL,
    request_id integer NOT NULL,
    rating integer NOT NULL,
    comment text,
    created_at timestamp without time zone,
    CONSTRAINT check_rating_range CHECK (((rating >= 1) AND (rating <= 5)))
);


--
-- Name: expert_ratings_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.expert_ratings_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: expert_ratings_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.expert_ratings_id_seq OWNED BY public.expert_ratings.id;


--
-- Name: expert_responses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.expert_responses (
    id integer NOT NULL,
    request_id integer NOT NULL,
    expert_id integer NOT NULL,
    cover_letter text NOT NULL,
    price numeric(10,2) NOT NULL,
    status public.response_status_enum NOT NULL,
    created_at timestamp without time zone
);


--
-- Name: expert_responses_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.expert_responses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: expert_responses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.expert_responses_id_seq OWNED BY public.expert_responses.id;


--
-- Name: financial_transactions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.financial_transactions (
    id integer NOT NULL,
    request_id integer NOT NULL,
    user_id integer NOT NULL,
    expert_id integer,
    amount numeric(10,2) NOT NULL,
    expert_amount numeric(10,2),
    admin_fee numeric(10,2),
    transaction_type character varying(50) NOT NULL,
    status character varying(50),
    payment_method character varying(50),
    payment_id character varying(255),
    payment_url character varying(500),
    transaction_metadata json,
    created_at timestamp without time zone,
    paid_at timestamp without time zone,
    completed_at timestamp without time zone,
    telegram_charge_id character varying(255),
    telegram_stars_amount integer
);


--
-- Name: financial_transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.financial_transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: financial_transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.financial_transactions_id_seq OWNED BY public.financial_transactions.id;


--
-- Name: idempotency_keys; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.idempotency_keys (
    key character varying(255) NOT NULL,
    response json NOT NULL,
    created_at timestamp without time zone,
    expires_at timestamp without time zone NOT NULL
);


--
-- Name: messages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.messages (
    id integer NOT NULL,
    room_id integer NOT NULL,
    sender_id integer NOT NULL,
    message_type character varying(20),
    content text NOT NULL,
    meta_data json,
    reactions jsonb,
    is_read boolean,
    is_deleted boolean,
    is_edited boolean,
    read_at timestamp without time zone,
    edited_at timestamp without time zone,
    created_at timestamp without time zone
);


--
-- Name: messages_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.messages_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: messages_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.messages_id_seq OWNED BY public.messages.id;


--
-- Name: ml_training_examples; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ml_training_examples (
    id integer NOT NULL,
    request_id integer NOT NULL,
    photo_id integer NOT NULL,
    diagnosis_id integer NOT NULL,
    expert_id integer NOT NULL,
    image_url character varying(500),
    ai_predictions jsonb NOT NULL,
    ai_top_prediction character varying(255),
    expert_label character varying(255) NOT NULL,
    was_corrected boolean NOT NULL,
    created_at timestamp without time zone NOT NULL,
    trained_at timestamp without time zone
);


--
-- Name: ml_training_examples_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.ml_training_examples_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: ml_training_examples_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.ml_training_examples_id_seq OWNED BY public.ml_training_examples.id;


--
-- Name: moderation_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.moderation_logs (
    id integer NOT NULL,
    user_id integer,
    chat_id character varying(100),
    message_text text,
    rule_id integer,
    action_taken character varying(20),
    created_at timestamp without time zone,
    moderator_id integer,
    moderator_note character varying(500)
);


--
-- Name: moderation_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.moderation_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: moderation_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.moderation_logs_id_seq OWNED BY public.moderation_logs.id;


--
-- Name: moderation_rules; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.moderation_rules (
    id integer NOT NULL,
    rule_type character varying(20) NOT NULL,
    pattern character varying(500) NOT NULL,
    action character varying(20),
    is_active boolean,
    created_at timestamp without time zone,
    created_by integer,
    description character varying(200),
    severity integer
);


--
-- Name: moderation_rules_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.moderation_rules_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: moderation_rules_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.moderation_rules_id_seq OWNED BY public.moderation_rules.id;


--
-- Name: notifications; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications (
    id integer NOT NULL,
    to_user_id integer NOT NULL,
    from_user_id integer,
    message text NOT NULL,
    is_read boolean NOT NULL,
    notification_type public.notification_type_enum NOT NULL,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: notifications_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.notifications_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: notifications_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.notifications_id_seq OWNED BY public.notifications.id;


--
-- Name: partner_plants; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.partner_plants (
    id integer NOT NULL,
    slug character varying(128) NOT NULL,
    display_name character varying(255) NOT NULL,
    species character varying(128) NOT NULL,
    disease_label character varying(255),
    ml_class_label character varying(255),
    care_profile json NOT NULL,
    partner_name character varying(128),
    partner_url character varying(512),
    image_url character varying(512),
    description text,
    is_active boolean NOT NULL,
    popularity_score double precision NOT NULL,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: partner_plants_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.partner_plants_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: partner_plants_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.partner_plants_id_seq OWNED BY public.partner_plants.id;


--
-- Name: rate_limit_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.rate_limit_logs (
    id integer NOT NULL,
    user_id integer NOT NULL,
    action character varying(100) NOT NULL,
    "timestamp" timestamp without time zone,
    blocked boolean
);


--
-- Name: rate_limit_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.rate_limit_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: rate_limit_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.rate_limit_logs_id_seq OWNED BY public.rate_limit_logs.id;


--
-- Name: recommendation_feedback; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.recommendation_feedback (
    id integer NOT NULL,
    user_id integer,
    session_id character varying(64),
    item_type character varying(32) NOT NULL,
    item_id character varying(128) NOT NULL,
    feedback smallint NOT NULL,
    algorithm character varying(32) NOT NULL,
    ab_variant character varying(16) NOT NULL,
    request_id integer,
    context json,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: recommendation_feedback_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.recommendation_feedback_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: recommendation_feedback_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.recommendation_feedback_id_seq OWNED BY public.recommendation_feedback.id;


--
-- Name: recommendation_impressions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.recommendation_impressions (
    id integer NOT NULL,
    user_id integer,
    session_id character varying(64),
    ab_variant character varying(16) NOT NULL,
    request_id integer,
    payload json,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: recommendation_impressions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.recommendation_impressions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: recommendation_impressions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.recommendation_impressions_id_seq OWNED BY public.recommendation_impressions.id;


--
-- Name: recommendation_interactions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.recommendation_interactions (
    id integer NOT NULL,
    user_id integer NOT NULL,
    item_id character varying(128) NOT NULL,
    item_type character varying(32) NOT NULL,
    weight double precision NOT NULL,
    event_time timestamp without time zone NOT NULL,
    request_id integer,
    meta json
);


--
-- Name: recommendation_interactions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.recommendation_interactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: recommendation_interactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.recommendation_interactions_id_seq OWNED BY public.recommendation_interactions.id;


--
-- Name: recovery_trackers; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.recovery_trackers (
    id integer NOT NULL,
    diagnosis_id integer NOT NULL,
    client_id integer NOT NULL,
    scheduled_date timestamp without time zone NOT NULL,
    status public.tracker_status_enum NOT NULL,
    follow_up_photos jsonb NOT NULL,
    created_at timestamp without time zone NOT NULL,
    updated_at timestamp without time zone NOT NULL
);


--
-- Name: recovery_trackers_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.recovery_trackers_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: recovery_trackers_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.recovery_trackers_id_seq OWNED BY public.recovery_trackers.id;


--
-- Name: referral_clicks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.referral_clicks (
    id integer NOT NULL,
    referral_code character varying(50) NOT NULL,
    referrer_id integer NOT NULL,
    ip_address character varying(45),
    user_agent character varying(500),
    converted boolean,
    converted_user_id integer,
    created_at timestamp without time zone
);


--
-- Name: referral_clicks_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.referral_clicks_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: referral_clicks_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.referral_clicks_id_seq OWNED BY public.referral_clicks.id;


--
-- Name: referral_profiles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.referral_profiles (
    id integer NOT NULL,
    user_id integer NOT NULL,
    referrer_id integer,
    referral_code character varying(50) NOT NULL,
    bonus_balance numeric(10,2),
    total_earned numeric(10,2),
    total_spent numeric(10,2),
    total_clicks integer,
    total_conversions integer,
    is_active boolean,
    commission_percent integer,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: referral_profiles_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.referral_profiles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: referral_profiles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.referral_profiles_id_seq OWNED BY public.referral_profiles.id;


--
-- Name: request_photos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.request_photos (
    id integer NOT NULL,
    diagnostic_request_id integer NOT NULL,
    s3_url character varying(500) NOT NULL,
    thumbnail_url character varying(500),
    is_main boolean NOT NULL,
    uploaded_at timestamp without time zone NOT NULL,
    ml_status public.request_photo_ml_status_enum NOT NULL,
    primary_diseases jsonb,
    analysis_report text
);


--
-- Name: request_photos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.request_photos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: request_photos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.request_photos_id_seq OWNED BY public.request_photos.id;


--
-- Name: requests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.requests (
    id integer NOT NULL,
    client_id integer NOT NULL,
    status public.request_status_enum NOT NULL,
    description text NOT NULL,
    care_conditions jsonb NOT NULL,
    payment_status public.payment_status_enum NOT NULL,
    created_at timestamp without time zone NOT NULL,
    updated_at timestamp without time zone NOT NULL
);


--
-- Name: requests_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.requests_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: requests_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.requests_id_seq OWNED BY public.requests.id;


--
-- Name: satellite_fields; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.satellite_fields (
    id integer NOT NULL,
    user_id integer NOT NULL,
    name character varying(100) NOT NULL,
    geometry text NOT NULL,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: satellite_fields_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.satellite_fields_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: satellite_fields_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.satellite_fields_id_seq OWNED BY public.satellite_fields.id;


--
-- Name: satellite_reports; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.satellite_reports (
    id integer NOT NULL,
    user_id integer NOT NULL,
    field_id integer,
    culture character varying(50) NOT NULL,
    symptoms text NOT NULL,
    text text NOT NULL,
    lat double precision NOT NULL,
    lng double precision NOT NULL,
    photo_path character varying(255),
    status character varying(20) NOT NULL,
    expert_id integer,
    request_id integer,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: satellite_reports_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.satellite_reports_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: satellite_reports_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.satellite_reports_id_seq OWNED BY public.satellite_reports.id;


--
-- Name: satellite_scans; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.satellite_scans (
    id integer NOT NULL,
    field_id integer NOT NULL,
    ndvi double precision,
    ndre double precision,
    evi double precision,
    cloud_cover double precision,
    risk_level character varying(20),
    scan_date timestamp without time zone NOT NULL,
    created_at timestamp without time zone
);


--
-- Name: satellite_scans_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.satellite_scans_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: satellite_scans_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.satellite_scans_id_seq OWNED BY public.satellite_scans.id;


--
-- Name: satellite_weather; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.satellite_weather (
    id integer NOT NULL,
    field_id integer NOT NULL,
    temperature double precision,
    precipitation double precision,
    humidity double precision,
    wind_speed double precision,
    recorded_at timestamp without time zone
);


--
-- Name: satellite_weather_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.satellite_weather_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: satellite_weather_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.satellite_weather_id_seq OWNED BY public.satellite_weather.id;


--
-- Name: telegram_integrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.telegram_integrations (
    id integer NOT NULL,
    user_id integer NOT NULL,
    chat_id character varying(50),
    is_active boolean,
    verification_code character varying(10),
    verification_expires_at timestamp without time zone,
    created_at timestamp without time zone,
    verified_at timestamp without time zone,
    updated_at timestamp without time zone,
    notifications_sent integer,
    notifications_failed integer,
    last_notification_at timestamp without time zone
);


--
-- Name: telegram_integrations_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.telegram_integrations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: telegram_integrations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.telegram_integrations_id_seq OWNED BY public.telegram_integrations.id;


--
-- Name: transactions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.transactions (
    id integer NOT NULL,
    expert_id integer NOT NULL,
    request_id integer,
    amount numeric(10,2) NOT NULL,
    type public.transaction_type_enum NOT NULL,
    status public.transaction_status_enum NOT NULL,
    created_at timestamp without time zone
);


--
-- Name: transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.transactions_id_seq OWNED BY public.transactions.id;


--
-- Name: treatment_checklists; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.treatment_checklists (
    id integer NOT NULL,
    title character varying(255) NOT NULL,
    disease_label character varying(255) NOT NULL,
    species character varying(128),
    steps json NOT NULL,
    context_tags json NOT NULL,
    success_rate double precision NOT NULL,
    source_cases integer NOT NULL,
    is_active boolean NOT NULL,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: treatment_checklists_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.treatment_checklists_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: treatment_checklists_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.treatment_checklists_id_seq OWNED BY public.treatment_checklists.id;


--
-- Name: treatment_histories; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.treatment_histories (
    id integer NOT NULL,
    diagnosis_id integer NOT NULL,
    client_id integer NOT NULL,
    tracker_id integer,
    comment text NOT NULL,
    update_plan text,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: treatment_histories_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.treatment_histories_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: treatment_histories_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.treatment_histories_id_seq OWNED BY public.treatment_histories.id;


--
-- Name: user_settings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_settings (
    id integer NOT NULL,
    user_id integer NOT NULL,
    voice_notifications boolean,
    text_notifications boolean,
    quiet_hours_enabled boolean,
    quiet_hours_start integer,
    quiet_hours_end integer,
    voice_language character varying(2),
    voice_speed character varying(10),
    notification_types json,
    created_at timestamp without time zone,
    updated_at timestamp without time zone
);


--
-- Name: user_settings_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.user_settings_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: user_settings_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.user_settings_id_seq OWNED BY public.user_settings.id;


--
-- Name: user_warnings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_warnings (
    id integer NOT NULL,
    user_id integer,
    reason character varying(500),
    moderator_id integer,
    created_at timestamp without time zone,
    expires_at timestamp without time zone,
    is_active boolean
);


--
-- Name: user_warnings_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.user_warnings_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: user_warnings_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.user_warnings_id_seq OWNED BY public.user_warnings.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id integer NOT NULL,
    email character varying(255) NOT NULL,
    username character varying(100) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role public.user_role_enum NOT NULL,
    is_verified boolean NOT NULL,
    created_at timestamp without time zone,
    webhook_url character varying(500),
    refresh_token character varying(500),
    full_name character varying(255),
    phone character varying(50),
    avatar character varying(500),
    bio text,
    language character varying(5) DEFAULT 'ru'::character varying NOT NULL,
    is_blocked boolean NOT NULL,
    block_reason character varying(500),
    blocked_at timestamp without time zone,
    is_muted boolean NOT NULL,
    muted_until timestamp without time zone
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: webhook_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.webhook_events (
    id integer NOT NULL,
    event_type character varying(100) NOT NULL,
    payload json NOT NULL,
    url character varying(500) NOT NULL,
    attempts integer,
    max_attempts integer,
    next_retry_at timestamp without time zone,
    last_error text,
    status character varying(50),
    created_at timestamp without time zone,
    completed_at timestamp without time zone
);


--
-- Name: webhook_events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.webhook_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: webhook_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.webhook_events_id_seq OWNED BY public.webhook_events.id;


--
-- Name: withdrawal_requests; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.withdrawal_requests (
    id integer NOT NULL,
    expert_id integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    status character varying(50),
    payment_details json,
    created_at timestamp without time zone,
    processed_at timestamp without time zone,
    rejection_reason character varying(500)
);


--
-- Name: withdrawal_requests_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.withdrawal_requests_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: withdrawal_requests_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.withdrawal_requests_id_seq OWNED BY public.withdrawal_requests.id;


--
-- Name: bonus_transactions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bonus_transactions ALTER COLUMN id SET DEFAULT nextval('public.bonus_transactions_id_seq'::regclass);


--
-- Name: chat_groups id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_groups ALTER COLUMN id SET DEFAULT nextval('public.chat_groups_id_seq'::regclass);


--
-- Name: chat_rooms id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms ALTER COLUMN id SET DEFAULT nextval('public.chat_rooms_id_seq'::regclass);


--
-- Name: complaints id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.complaints ALTER COLUMN id SET DEFAULT nextval('public.complaints_id_seq'::regclass);


--
-- Name: diagnoses id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.diagnoses ALTER COLUMN id SET DEFAULT nextval('public.diagnoses_id_seq'::regclass);


--
-- Name: directory_diseases id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.directory_diseases ALTER COLUMN id SET DEFAULT nextval('public.directory_diseases_id_seq'::regclass);


--
-- Name: expert_applications id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_applications ALTER COLUMN id SET DEFAULT nextval('public.expert_applications_id_seq'::regclass);


--
-- Name: expert_balances id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_balances ALTER COLUMN id SET DEFAULT nextval('public.expert_balances_id_seq'::regclass);


--
-- Name: expert_ratings id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_ratings ALTER COLUMN id SET DEFAULT nextval('public.expert_ratings_id_seq'::regclass);


--
-- Name: expert_responses id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_responses ALTER COLUMN id SET DEFAULT nextval('public.expert_responses_id_seq'::regclass);


--
-- Name: financial_transactions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.financial_transactions ALTER COLUMN id SET DEFAULT nextval('public.financial_transactions_id_seq'::regclass);


--
-- Name: messages id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages ALTER COLUMN id SET DEFAULT nextval('public.messages_id_seq'::regclass);


--
-- Name: ml_training_examples id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ml_training_examples ALTER COLUMN id SET DEFAULT nextval('public.ml_training_examples_id_seq'::regclass);


--
-- Name: moderation_logs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_logs ALTER COLUMN id SET DEFAULT nextval('public.moderation_logs_id_seq'::regclass);


--
-- Name: moderation_rules id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_rules ALTER COLUMN id SET DEFAULT nextval('public.moderation_rules_id_seq'::regclass);


--
-- Name: notifications id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications ALTER COLUMN id SET DEFAULT nextval('public.notifications_id_seq'::regclass);


--
-- Name: partner_plants id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.partner_plants ALTER COLUMN id SET DEFAULT nextval('public.partner_plants_id_seq'::regclass);


--
-- Name: rate_limit_logs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.rate_limit_logs ALTER COLUMN id SET DEFAULT nextval('public.rate_limit_logs_id_seq'::regclass);


--
-- Name: recommendation_feedback id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_feedback ALTER COLUMN id SET DEFAULT nextval('public.recommendation_feedback_id_seq'::regclass);


--
-- Name: recommendation_impressions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_impressions ALTER COLUMN id SET DEFAULT nextval('public.recommendation_impressions_id_seq'::regclass);


--
-- Name: recommendation_interactions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_interactions ALTER COLUMN id SET DEFAULT nextval('public.recommendation_interactions_id_seq'::regclass);


--
-- Name: recovery_trackers id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recovery_trackers ALTER COLUMN id SET DEFAULT nextval('public.recovery_trackers_id_seq'::regclass);


--
-- Name: referral_clicks id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_clicks ALTER COLUMN id SET DEFAULT nextval('public.referral_clicks_id_seq'::regclass);


--
-- Name: referral_profiles id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_profiles ALTER COLUMN id SET DEFAULT nextval('public.referral_profiles_id_seq'::regclass);


--
-- Name: request_photos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.request_photos ALTER COLUMN id SET DEFAULT nextval('public.request_photos_id_seq'::regclass);


--
-- Name: requests id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.requests ALTER COLUMN id SET DEFAULT nextval('public.requests_id_seq'::regclass);


--
-- Name: satellite_fields id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_fields ALTER COLUMN id SET DEFAULT nextval('public.satellite_fields_id_seq'::regclass);


--
-- Name: satellite_reports id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_reports ALTER COLUMN id SET DEFAULT nextval('public.satellite_reports_id_seq'::regclass);


--
-- Name: satellite_scans id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_scans ALTER COLUMN id SET DEFAULT nextval('public.satellite_scans_id_seq'::regclass);


--
-- Name: satellite_weather id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_weather ALTER COLUMN id SET DEFAULT nextval('public.satellite_weather_id_seq'::regclass);


--
-- Name: telegram_integrations id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telegram_integrations ALTER COLUMN id SET DEFAULT nextval('public.telegram_integrations_id_seq'::regclass);


--
-- Name: transactions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transactions ALTER COLUMN id SET DEFAULT nextval('public.transactions_id_seq'::regclass);


--
-- Name: treatment_checklists id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_checklists ALTER COLUMN id SET DEFAULT nextval('public.treatment_checklists_id_seq'::regclass);


--
-- Name: treatment_histories id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_histories ALTER COLUMN id SET DEFAULT nextval('public.treatment_histories_id_seq'::regclass);


--
-- Name: user_settings id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_settings ALTER COLUMN id SET DEFAULT nextval('public.user_settings_id_seq'::regclass);


--
-- Name: user_warnings id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_warnings ALTER COLUMN id SET DEFAULT nextval('public.user_warnings_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: webhook_events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.webhook_events ALTER COLUMN id SET DEFAULT nextval('public.webhook_events_id_seq'::regclass);


--
-- Name: withdrawal_requests id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.withdrawal_requests ALTER COLUMN id SET DEFAULT nextval('public.withdrawal_requests_id_seq'::regclass);


--
-- Data for Name: bonus_transactions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.bonus_transactions (id, user_id, amount, balance_after, type, status, description, reference_id, extra_data, created_at, completed_at) FROM stdin;
\.


--
-- Data for Name: chat_groups; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.chat_groups (id, group_id, invite_link, status, request_id, client_id, expert_id, extra_data, created_at, occupied_at, closed_at, updated_at) FROM stdin;
\.


--
-- Data for Name: chat_rooms; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.chat_rooms (id, request_id, client_id, expert_id, status, last_message, last_message_at, last_message_sender_id, client_unread, expert_unread, created_at, updated_at) FROM stdin;
1	2	1	2	active	Да конечно	2026-10-28 14:54:30	2	0	0	2026-10-28 14:51:30	2026-10-28 14:54:30
2	3	1	4	active	после размута	2026-12-19 16:59:01.497318	1	3	0	2026-12-19 13:23:21.632321	2026-12-19 16:59:01.503025
\.


--
-- Data for Name: complaints; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.complaints (id, user_id, complaint_type, target_id, text, voice_note_url, voice_note_duration, transcription, status, admin_response, resolved_at, resolved_by, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: crdt_documents; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.crdt_documents (id, doc_type, scope_key, owner_id, request_id, merged_state, version_clock, finalized_at, created_at, updated_at) FROM stdin;
1bff5604-4fa7-451e-aa6c-a6d64d8db2cc	follow_up_draft	8	1	8	{}	0	\N	2026-12-19 21:54:51.373726	2026-12-19 21:54:51.373753
0fe91698-db18-4184-9d58-0a14ec941c07	diagnosis_draft	8	2	8	{}	0	\N	2026-12-19 21:55:40.497243	2026-12-19 21:55:40.497264
13d8c31c-88ce-4f40-95d2-0f4757230b11	request_draft	draft-2f97a75f-811b-4064-8e2a-71eab0f87c82	1	\N	{"description": {"value": "test", "lamport": 6, "node_id": "node-96b2dab6-723c-4ee3-aeac-3042d10c4586", "deleted": false}}	6	\N	2026-12-19 13:59:25.623243	2026-12-19 13:59:46.206253
49c30f8a-d44f-4d2a-81b6-94a1ac8d1c80	follow_up_draft	5	1	5	{}	0	\N	2026-12-19 14:00:25.088981	2026-12-19 14:00:25.0891
e519b24e-dea7-4cb6-b03c-7f19bd39484b	follow_up_draft	4	1	4	{}	0	\N	2026-12-19 17:57:01.979072	2026-12-19 17:57:01.979109
894bfa49-5e56-4b43-8bdb-e95f18b710a3	diagnosis_draft	4	2	4	{}	0	\N	2026-12-19 18:05:51.050039	2026-12-19 18:05:51.050131
dd9867f0-f788-4f90-86ae-13be708c2c39	follow_up_draft	3	1	3	{}	0	\N	2026-12-19 18:30:10.180875	2026-12-19 18:30:10.181048
8168870b-e00d-4f0e-81ed-5fffe11487bb	request_draft	draft-217085aa-be29-4d44-b908-cf21efddb4e0	1	\N	{"description": {"value": "\\u0422\\u0435\\u0441\\u0442", "lamport": 3, "node_id": "node-f189175f-20c7-447c-89b0-f265940069be", "deleted": false}, "care_conditions_json": {"value": "{\\"light\\":\\"\\u0422\\u0435\\u043d\\u044c\\",\\"watering\\":\\"\\u041e\\u0431\\u0438\\u043b\\u044c\\u043d\\u044b\\u0439, 2-3 \\u0440\\u0430\\u0437\\u0430 \\u0432 \\u043d\\u0435\\u0434\\u0435\\u043b\\u044e\\",\\"soil\\":\\"\\u0414\\u043b\\u044f \\u043f\\u0430\\u043b\\u044c\\u043c \\u0438 \\u0444\\u0438\\u043a\\u0443\\u0441\\u043e\\u0432\\"}", "lamport": 6, "node_id": "node-f189175f-20c7-447c-89b0-f265940069be", "deleted": false}}	6	\N	2026-12-19 20:29:26.614954	2026-12-19 20:29:51.062052
5abf7be7-1348-45c7-9f56-926119d46a50	follow_up_draft	6	1	6	{}	0	\N	2026-12-19 20:29:52.120174	2026-12-19 20:29:52.122805
4bd35a1b-648a-410b-95d2-a03c875192c5	diagnosis_draft	6	2	6	{}	0	\N	2026-12-19 20:43:00.186838	2026-12-19 20:43:00.186862
9eac8086-a5f3-4608-a41a-8d7b61f7b2a0	follow_up_draft	7	1	7	{}	0	\N	2026-12-19 21:08:11.120441	2026-12-19 21:08:11.132764
63f52317-211f-43f6-afed-8a46e96bc8b1	diagnosis_draft	7	2	7	{}	0	\N	2026-12-19 21:15:24.738354	2026-12-19 21:15:24.738378
4c86bab7-e346-4be3-a655-1218dada72c5	request_draft	draft-f14a5c06-6cc9-4d32-8c50-0414bd63597d	1	\N	{"description": {"value": "final_potato", "lamport": 7, "node_id": "node-f189175f-20c7-447c-89b0-f265940069be", "deleted": false}}	7	\N	2026-12-19 21:57:18.056259	2026-12-19 21:57:28.378132
f15bc7ac-074f-4ef6-9fef-9478389deee2	follow_up_draft	9	1	9	{}	0	\N	2026-12-19 21:57:30.674555	2026-12-19 21:57:30.674576
a43f86d0-e918-40cc-96fb-64b9f34f5478	request_draft	draft-ff9cc268-ed2c-40f1-8b79-6a6198a998dc	1	\N	{"description": {"value": "final Test", "lamport": 7, "node_id": "node-f189175f-20c7-447c-89b0-f265940069be", "deleted": false}, "care_conditions_json": {"value": "{\\"light\\":\\"\\u042f\\u0440\\u043a\\u0438\\u0439 \\u043f\\u0440\\u044f\\u043c\\u043e\\u0439 \\u0441\\u0432\\u0435\\u0442\\",\\"watering\\":\\"\\u041e\\u0431\\u0438\\u043b\\u044c\\u043d\\u044b\\u0439, 2-3 \\u0440\\u0430\\u0437\\u0430 \\u0432 \\u043d\\u0435\\u0434\\u0435\\u043b\\u044e\\",\\"soil\\":\\"\\u0423\\u043d\\u0438\\u0432\\u0435\\u0440\\u0441\\u0430\\u043b\\u044c\\u043d\\u044b\\u0439\\"}", "lamport": 6, "node_id": "node-f189175f-20c7-447c-89b0-f265940069be", "deleted": false}}	7	\N	2026-12-19 21:54:04.181683	2026-12-19 21:54:18.575693
cf2deb0d-6bd1-422f-a001-ed8bda077438	diagnosis_draft	9	2	9	{}	0	\N	2026-12-19 21:58:30.759689	2026-12-19 21:58:30.759721
\.


--
-- Data for Name: crdt_operations; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.crdt_operations (id, document_id, actor_id, node_id, lamport, op_type, field_key, value, created_at) FROM stdin;
f1e1a6e5-d04f-48eb-ab30-fbf7267caef7	13d8c31c-88ce-4f40-95d2-0f4757230b11	1	node-96b2dab6-723c-4ee3-aeac-3042d10c4586	1	set	description	tnc	2026-12-19 13:59:31.838274
17932ec7-58c9-40df-88a7-985e0c3e1975	13d8c31c-88ce-4f40-95d2-0f4757230b11	1	node-96b2dab6-723c-4ee3-aeac-3042d10c4586	2	set	description	tnc==	2026-12-19 13:59:33.015458
d19972bd-a3ac-4404-871a-0c5013b423cd	13d8c31c-88ce-4f40-95d2-0f4757230b11	1	node-96b2dab6-723c-4ee3-aeac-3042d10c4586	3	set	description	t	2026-12-19 13:59:35.304102
70c0a7dc-008c-4201-a059-aed7e9912712	13d8c31c-88ce-4f40-95d2-0f4757230b11	1	node-96b2dab6-723c-4ee3-aeac-3042d10c4586	4	set	description	te	2026-12-19 13:59:36.52577
20937a98-2c9b-462a-bf67-ac43aff2f4cf	13d8c31c-88ce-4f40-95d2-0f4757230b11	1	node-96b2dab6-723c-4ee3-aeac-3042d10c4586	5	set	description	test	2026-12-19 13:59:37.133109
a73716c6-61b9-4a0b-8bc8-c36a7d9d0fb1	13d8c31c-88ce-4f40-95d2-0f4757230b11	1	node-96b2dab6-723c-4ee3-aeac-3042d10c4586	6	set	description	test	2026-12-19 13:59:46.209149
6cd1f34a-b204-4bc2-b608-419bc582aa96	8168870b-e00d-4f0e-81ed-5fffe11487bb	1	node-f189175f-20c7-447c-89b0-f265940069be	1	set	description	Тест	2026-12-19 20:29:39.905697
35c15989-c85c-4beb-8f77-593fb79d730e	8168870b-e00d-4f0e-81ed-5fffe11487bb	1	node-f189175f-20c7-447c-89b0-f265940069be	2	set	care_conditions_json	{"light":"Тень"}	2026-12-19 20:29:49.135472
bcfd0f7f-8a91-4981-8162-b421bfcd732a	8168870b-e00d-4f0e-81ed-5fffe11487bb	1	node-f189175f-20c7-447c-89b0-f265940069be	3	set	description	Тест	2026-12-19 20:29:49.740148
d980630a-e1b0-4464-8859-ab2503473018	8168870b-e00d-4f0e-81ed-5fffe11487bb	1	node-f189175f-20c7-447c-89b0-f265940069be	4	set	care_conditions_json	{"light":"Тень"}	2026-12-19 20:29:50.078768
e70f5560-c4db-42ad-a0d2-779931db960b	8168870b-e00d-4f0e-81ed-5fffe11487bb	1	node-f189175f-20c7-447c-89b0-f265940069be	5	set	care_conditions_json	{"light":"Тень","watering":"Обильный, 2-3 раза в неделю"}	2026-12-19 20:29:50.508888
1c614942-266c-44c0-906e-de79eeefcb00	8168870b-e00d-4f0e-81ed-5fffe11487bb	1	node-f189175f-20c7-447c-89b0-f265940069be	6	set	care_conditions_json	{"light":"Тень","watering":"Обильный, 2-3 раза в неделю","soil":"Для пальм и фикусов"}	2026-12-19 20:29:51.3091
37d23b5f-14a9-48f3-a89f-56597d356177	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	1	set	description	fin	2026-12-19 21:54:07.879606
651f7b06-641f-4280-90ed-70c077def2ec	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	2	set	description	final Te	2026-12-19 21:54:09.608188
accc33a4-de2c-4394-b75f-65d1e894b79d	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	3	set	description	final Test	2026-12-19 21:54:10.315313
b11fc0d0-b40a-4ba2-be9f-51ed07e83d5f	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	4	set	care_conditions_json	{"light":"Яркий прямой свет"}	2026-12-19 21:54:13.083881
bb316e86-a220-4a3e-8b2a-7f8b9161510b	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	5	set	care_conditions_json	{"light":"Яркий прямой свет","watering":"Обильный, 2-3 раза в неделю"}	2026-12-19 21:54:14.818785
22344dd6-c40a-4023-8ef5-7b84135339c2	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	6	set	care_conditions_json	{"light":"Яркий прямой свет","watering":"Обильный, 2-3 раза в неделю","soil":"Универсальный"}	2026-12-19 21:54:17.47148
7ac7bd94-cd83-4a83-8882-3dd649c74f49	a43f86d0-e918-40cc-96fb-64b9f34f5478	1	node-f189175f-20c7-447c-89b0-f265940069be	7	set	description	final Test	2026-12-19 21:54:18.579998
7831d969-27bc-48a8-9677-5328f1bfa573	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	1	set	description	finak	2026-12-19 21:57:22.296086
bb0dcda6-c8a2-4831-ae98-14fd410b120c	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	2	set	description	final	2026-12-19 21:57:23.17589
2741f8d1-59fc-48b5-b818-04060974fdb1	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	3	set	description	final_	2026-12-19 21:57:23.718208
c9b6c74c-4080-486d-8d0c-c6cda071efb2	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	4	set	description	final_po	2026-12-19 21:57:24.654192
a2437307-ec35-44c5-8fd5-c441e287b5bc	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	5	set	description	final_potat	2026-12-19 21:57:25.853421
24ca0ef6-e67c-4538-acec-0f6b22883665	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	6	set	description	final_potato	2026-12-19 21:57:26.358426
cd649e28-62ab-471b-aa80-efd601888005	4c86bab7-e346-4be3-a655-1218dada72c5	1	node-f189175f-20c7-447c-89b0-f265940069be	7	set	description	final_potato	2026-12-19 21:57:28.382749
\.


--
-- Data for Name: diagnoses; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.diagnoses (id, request_id, expert_id, qr_token, plant_name, diagnosis_text, treatment_text, treatment_plan, prevention, recommendation, created_at, updated_at) FROM stdin;
1	2	2	\N	Томат	Фитофтороз	На листьях томатов появились бурые пятна. Вероятная причина — грибковая инфекция (фитофтороз или альтернариоз), развитию которой способствует повышенная влажность и перепады температур. Без лечения болезнь быстро распространяется на стебли и плоды, что может привести к потере урожая.	Удалить пораженные листья (и больные растения целиком, если поражение сильное) и сжечь их. Не оставлять в компосте. Обработать растения фунгицидами (например, бордоская жидкость, «Фитоспорин», «Ридомил Голд» — выбрать один по инструкции). Повторить обработку через 7–10 дней, чередуя препараты. Прекратить полив по листьям, поливать только под корень, лучше утром.	Выбирать устойчивые к болезням сорта. Обрабатывать растения биопрепаратами (например, «Фитоспорин») в начале сезона и после дождей.	При похолодании укрывать растения или использовать временные укрытия. Не загущать посадки и соблюдать севооборот.	2026-10-28 15:10:00	2026-10-28 15:10:00
2	3	4	\N	\N	Парша яблони	Обработать фунгицидами	Повторить через 10 дней	Убирать опавшие листья	Проредить крону	2026-12-19 13:23:58.643388	2026-12-19 13:23:58.643427
\.


--
-- Data for Name: directory_diseases; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.directory_diseases (id, name, description, symptoms, treatment_general) FROM stdin;
1	Фитофтороз	Грибковое заболевание паслёновых, быстро распространяющееся при высокой влажности.	Бурые пятна на листьях, белый налёт с изнанки, побурение стеблей и плодов.	Удалить поражённые листья, обработать фунгицидами («Фитоспорин», «Ридомил Голд»), повторить через 7–10 дней, поливать под корень.
2	Мучнистая роса	Грибковая болезнь, поражающая листья и побеги.	Белый мучнистый налёт на листьях, скручивание и усыхание листвы.	Обработать серосодержащими препаратами или биофунгицидами, проветривать посадки, не загущать.
3	Альтернариоз	Грибковая инфекция с концентрическими пятнами на листьях.	Тёмно-бурые пятна с концентрическими кольцами, жёлтый ореол, опадание листьев.	Удалить заражённые части растения, обработать медьсодержащими фунгицидами, соблюдать севооборот.
\.


--
-- Data for Name: expert_applications; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.expert_applications (id, expert_id, admin_id, status, rejection_comment, created_at, note) FROM stdin;
1	2	3	approved	\N	2026-10-27 09:05:00	\N
2	4	3	accepted	\N	2026-12-19 13:22:31.279595	Опытный агроном, 10 лет работаю с томатами и яблонями, готов консультировать.
5	1	\N	pending	\N	2026-12-19 21:00:30.19365	111111111111111111111111111111111111111
\.


--
-- Data for Name: expert_balances; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.expert_balances (id, expert_id, total_earned, available_balance, pending_balance, updated_at) FROM stdin;
1	2	28.00	28.00	0.00	2026-10-28 14:51:00
2	4	35.00	35.00	0.00	2026-12-19 13:33:25.24786
\.


--
-- Data for Name: expert_ratings; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.expert_ratings (id, client_id, expert_id, request_id, rating, comment, created_at) FROM stdin;
1	1	4	3	5	Спасибо, помогло!	2026-12-19 13:26:15.959904
\.


--
-- Data for Name: expert_responses; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.expert_responses (id, request_id, expert_id, cover_letter, price, status, created_at) FROM stdin;
1	2	2	Я знаю, что с вашим растением, могу помочь и расписать лечение	40.00	accepted	2026-10-28 14:45:00
2	3	4	Вижу признаки парши яблони, помогу составить план лечения.	50.00	accepted	2026-12-19 13:22:58.95925
3	5	2	test	1000.00	pending	2026-12-19 17:59:09.499307
4	4	2	Помогу	15.00	pending	2026-12-19 20:17:33.86736
\.


--
-- Data for Name: financial_transactions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.financial_transactions (id, request_id, user_id, expert_id, amount, expert_amount, admin_fee, transaction_type, status, payment_method, payment_id, payment_url, transaction_metadata, created_at, paid_at, completed_at, telegram_charge_id, telegram_stars_amount) FROM stdin;
1	2	1	2	40.00	28.00	12.00	payment	completed	card	demo-payment-0001	\N	{}	2026-10-28 14:50:00	2026-10-28 14:51:00	2026-10-28 14:51:00	\N	\N
3	3	1	4	50.00	35.00	15.00	payment	completed	card	PAY_ba1a0f5c6eb5	/api/v1/finance/payments/mock-pay/3?amount=50.0	{"response_id": 2, "expert_name": "client2"}	2026-12-19 13:23:07.400618	2026-12-19 13:23:14.057512	\N	\N	\N
4	3	4	4	35.00	\N	\N	expert_earning	completed	\N	\N	\N	{}	2026-12-19 13:23:14.203647	2026-12-19 13:23:14.201071	\N	\N	\N
2	3	1	4	50.00	\N	\N	payment	failed	\N	\N	\N	{}	2026-12-19 13:23:07.076519	\N	\N	\N	\N
\.


--
-- Data for Name: idempotency_keys; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.idempotency_keys (key, response, created_at, expires_at) FROM stdin;
\.


--
-- Data for Name: messages; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.messages (id, room_id, sender_id, message_type, content, meta_data, reactions, is_read, is_deleted, is_edited, read_at, edited_at, created_at) FROM stdin;
1	1	1	text	Здравствуйте	{}	{}	t	f	f	\N	\N	2026-10-28 14:52:00
2	1	2	text	здравствуйте	{}	{}	t	f	f	\N	\N	2026-10-28 14:53:00
3	1	1	text	Можете подсказать, как мне следует лечить мое растение ?	{}	{}	t	f	f	\N	\N	2026-10-28 14:54:00
4	1	2	text	Да конечно	{}	{}	t	f	f	\N	\N	2026-10-28 14:54:30
5	2	1	text	Здравствуйте, посмотрите фото пожалуйста	{}	{}	f	f	f	\N	\N	2026-12-19 13:23:58.195569
6	2	4	text	Добрый день, уже смотрю	{}	{}	f	f	f	\N	\N	2026-12-19 13:23:58.334617
7	2	1	text	после размута	{}	{}	f	f	f	\N	\N	2026-12-19 16:59:01.518277
\.


--
-- Data for Name: ml_training_examples; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ml_training_examples (id, request_id, photo_id, diagnosis_id, expert_id, image_url, ai_predictions, ai_top_prediction, expert_label, was_corrected, created_at, trained_at) FROM stdin;
\.


--
-- Data for Name: moderation_logs; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.moderation_logs (id, user_id, chat_id, message_text, rule_id, action_taken, created_at, moderator_id, moderator_note) FROM stdin;
\.


--
-- Data for Name: moderation_rules; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.moderation_rules (id, rule_type, pattern, action, is_active, created_at, created_by, description, severity) FROM stdin;
\.


--
-- Data for Name: notifications; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.notifications (id, to_user_id, from_user_id, message, is_read, notification_type, created_at) FROM stdin;
1	2	\N	Новая заявка #2. Требует внимания эксперта	t	in_app	2026-10-28 14:40:30
2	1	2	Эксперт откликнулся на вашу заявку #2! Стоимость: 40 Br	t	in_app	2026-10-28 14:45:30
3	2	1	Вы выбраны экспертом для заявки #2. Ожидайте оплаты от клиента	t	in_app	2026-10-28 14:49:00
4	2	\N	✅ Оплата заявки #2 прошла успешно! Сумма: 40.0 Br. Вы получите 28.0 Br	f	in_app	2026-10-28 14:51:00
5	2	1	Новое сообщение от ангелина	f	in_app	2026-10-28 14:54:00
6	1	2	Диагноз по заявке #2 готов	f	in_app	2026-10-28 15:10:00
7	2	1	Новая заявка #3! Требует внимания экспертов	f	in_app	2026-12-19 13:22:50.281701
8	4	1	Новая заявка #3! Требует внимания экспертов	f	in_app	2026-12-19 13:22:50.337005
9	4	1	🎉 Вас выбрали экспертом для заявки #3! Ожидайте оплаты от клиента.	f	in_app	2026-12-19 13:23:07.122581
10	1	4	💳 Эксперт выбран! Для продолжения необходимо оплатить услугу в размере 50.0 Br.	f	in_app	2026-12-19 13:23:07.165639
12	4	1	✅ Оплата заявки #3 прошла успешно! Сумма: 50.0 Br. Вы получите 35.0 Br	f	in_app	2026-12-19 13:23:14.243141
13	1	4	✅ Оплата заявки #3 прошла успешно! Эксперт приступит к работе.	f	in_app	2026-12-19 13:23:14.277272
14	1	4	Оплата заявки #3 выполнена! В реальном проекте средства будут зачислены после реальной оплаты.	f	in_app	2026-12-19 13:23:14.334571
15	1	4	Диагноз для заявки #3 готов! Диагноз: Парша яблони	f	in_app	2026-12-19 13:23:58.679259
16	2	1	Новая заявка #4! Требует внимания экспертов	f	in_app	2026-12-19 13:26:40.039508
17	4	1	Новая заявка #4! Требует внимания экспертов	f	in_app	2026-12-19 13:26:40.115431
18	2	1	Новая заявка #5! Требует внимания экспертов	f	in_app	2026-12-19 13:59:46.344235
19	4	1	Новая заявка #5! Требует внимания экспертов	f	in_app	2026-12-19 13:59:46.386365
20	1	2	Эксперт expert откликнулся на вашу заявку #5! Стоимость: 1000.0 Br	f	in_app	2026-12-19 17:59:19.792805
21	3	3	Проверка рассылки	f	in_app	2026-12-19 18:23:03.759206
22	1	2	Эксперт expert откликнулся на вашу заявку #4! Стоимость: 15.0 Br	f	in_app	2026-12-19 20:17:39.088045
23	2	1	Новая заявка #6! Требует внимания экспертов	f	in_app	2026-12-19 20:29:43.753616
24	4	1	Новая заявка #6! Требует внимания экспертов	f	in_app	2026-12-19 20:29:45.654932
25	2	1	Новая заявка #7! Требует внимания экспертов	f	in_app	2026-12-19 20:29:45.811796
26	4	1	Новая заявка #7! Требует внимания экспертов	f	in_app	2026-12-19 20:29:46.060393
27	2	1	Новая заявка #8! Требует внимания экспертов	f	in_app	2026-12-19 21:54:18.682701
28	4	1	Новая заявка #8! Требует внимания экспертов	f	in_app	2026-12-19 21:54:18.722093
29	2	1	Новая заявка #9! Требует внимания экспертов	f	in_app	2026-12-19 21:57:28.427084
30	4	1	Новая заявка #9! Требует внимания экспертов	f	in_app	2026-12-19 21:57:28.468055
\.


--
-- Data for Name: partner_plants; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.partner_plants (id, slug, display_name, species, disease_label, ml_class_label, care_profile, partner_name, partner_url, image_url, description, is_active, popularity_score, created_at) FROM stdin;
1	apple-apple-scab	Яблоня: парша	Apple	Apple scab	Apple Apple scab	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=apple-apple-scab	/static/plants/apple.jpg	Партнёрское растение: Яблоня: парша	t	0.5	2026-12-19 14:00:25.118029
2	apple-black-rot	Яблоня: чёрная гниль	Apple	Black rot	Apple Black rot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=apple-black-rot	/static/plants/apple.jpg	Партнёрское растение: Яблоня: чёрная гниль	t	0.5	2026-12-19 14:00:25.118066
3	apple-cedar-apple-rust	Яблоня: ржавчина	Apple	Cedar apple rust	Apple Cedar apple rust	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=apple-cedar-apple-rust	/static/plants/apple.jpg	Партнёрское растение: Яблоня: ржавчина	t	0.5	2026-12-19 14:00:25.11808
4	apple-healthy	Яблоня (здоровое растение)	Apple	healthy	Apple healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=apple-healthy	/static/plants/apple.jpg	Партнёрское растение: Яблоня (здоровое растение)	t	0.5	2026-12-19 14:00:25.118093
5	blueberry-healthy	Голубика (здоровое растение)	Blueberry	healthy	Blueberry healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=blueberry-healthy	/static/plants/blueberry.jpg	Партнёрское растение: Голубика (здоровое растение)	t	0.5	2026-12-19 14:00:25.118106
6	cherry-including-sour-powdery-mildew	Вишня: мучнистая роса	Cherry	(including sour) Powdery mildew	Cherry (including sour) Powdery mildew	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=cherry-including-sour-powdery-mildew	/static/plants/cherry.jpg	Партнёрское растение: Вишня: мучнистая роса	t	0.5	2026-12-19 14:00:25.118118
7	cherry-including-sour-healthy	Вишня (здоровое растение)	Cherry	(including sour) healthy	Cherry (including sour) healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=cherry-including-sour-healthy	/static/plants/cherry.jpg	Партнёрское растение: Вишня (здоровое растение)	t	0.5	2026-12-19 14:00:25.118131
8	corn-maize-cercospora-leaf-spot-gray-leaf-spot	Кукуруза: церкоспороз	Corn	(maize) Cercospora leaf spot Gray leaf spot	Corn (maize) Cercospora leaf spot Gray leaf spot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=corn-maize-cercospora-leaf-spot-gray-leaf-spot	/static/plants/corn.jpg	Партнёрское растение: Кукуруза: церкоспороз	t	0.5	2026-12-19 14:00:25.118144
9	corn-maize-common-rust	Кукуруза: обыкновенная ржавчина	Corn	(maize) Common rust	Corn (maize) Common rust	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=corn-maize-common-rust	/static/plants/corn.jpg	Партнёрское растение: Кукуруза: обыкновенная ржавчина	t	0.5	2026-12-19 14:00:25.118157
10	corn-maize-northern-leaf-blight	Кукуруза: северная пятнистость листьев	Corn	(maize) Northern Leaf Blight	Corn (maize) Northern Leaf Blight	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=corn-maize-northern-leaf-blight	/static/plants/corn.jpg	Партнёрское растение: Кукуруза: северная пятнистость листьев	t	0.5	2026-12-19 14:00:25.118169
11	corn-maize-healthy	Кукуруза (здоровое растение)	Corn	(maize) healthy	Corn (maize) healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=corn-maize-healthy	/static/plants/corn.jpg	Партнёрское растение: Кукуруза (здоровое растение)	t	0.5	2026-12-19 14:00:25.118182
12	grape-black-rot	Виноград: чёрная гниль	Grape	Black rot	Grape Black rot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=grape-black-rot	/static/plants/grape.jpg	Партнёрское растение: Виноград: чёрная гниль	t	0.5	2026-12-19 14:00:25.118194
13	grape-esca-black-measles	Виноград: эска	Grape	Esca (Black Measles)	Grape Esca (Black Measles)	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=grape-esca-black-measles	/static/plants/grape.jpg	Партнёрское растение: Виноград: эска	t	0.5	2026-12-19 14:00:25.118207
14	grape-leaf-blight-isariopsis-leaf-spot	Виноград: пятнистость листьев	Grape	Leaf blight (Isariopsis Leaf Spot)	Grape Leaf blight (Isariopsis Leaf Spot)	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=grape-leaf-blight-isariopsis-leaf-spot	/static/plants/grape.jpg	Партнёрское растение: Виноград: пятнистость листьев	t	0.5	2026-12-19 14:00:25.118219
15	grape-healthy	Виноград (здоровое растение)	Grape	healthy	Grape healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=grape-healthy	/static/plants/grape.jpg	Партнёрское растение: Виноград (здоровое растение)	t	0.5	2026-12-19 14:00:25.118231
16	orange-haunglongbing-citrus-greening	Апельсин: цитрусовое позеленение	Orange	Haunglongbing (Citrus greening)	Orange Haunglongbing (Citrus greening)	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=orange-haunglongbing-citrus-greening	/static/plants/orange.jpg	Партнёрское растение: Апельсин: цитрусовое позеленение	t	0.5	2026-12-19 14:00:25.118244
17	peach-bacterial-spot	Персик: бактериальная пятнистость	Peach	Bacterial spot	Peach Bacterial spot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=peach-bacterial-spot	/static/plants/peach.jpg	Партнёрское растение: Персик: бактериальная пятнистость	t	0.5	2026-12-19 14:00:25.118256
18	peach-healthy	Персик (здоровое растение)	Peach	healthy	Peach healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=peach-healthy	/static/plants/peach.jpg	Партнёрское растение: Персик (здоровое растение)	t	0.5	2026-12-19 14:00:25.118268
19	pepper-bell-bacterial-spot	Перец: бактериальная пятнистость	Pepper,	bell Bacterial spot	Pepper, bell Bacterial spot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=pepper-bell-bacterial-spot	/static/plants/pepper.jpg	Партнёрское растение: Перец: бактериальная пятнистость	t	0.5	2026-12-19 14:00:25.118281
20	pepper-bell-healthy	Перец (здоровое растение)	Pepper,	bell healthy	Pepper, bell healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=pepper-bell-healthy	/static/plants/pepper.jpg	Партнёрское растение: Перец (здоровое растение)	t	0.5	2026-12-19 14:00:25.118293
21	potato-early-blight	Картофель: альтернариоз	Potato	Early blight	Potato Early blight	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=potato-early-blight	/static/plants/potato.jpg	Партнёрское растение: Картофель: альтернариоз	t	0.5	2026-12-19 14:00:25.118305
22	potato-late-blight	Картофель: фитофтороз	Potato	Late blight	Potato Late blight	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=potato-late-blight	/static/plants/potato.jpg	Партнёрское растение: Картофель: фитофтороз	t	0.5	2026-12-19 14:00:25.118317
23	potato-healthy	Картофель (здоровое растение)	Potato	healthy	Potato healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=potato-healthy	/static/plants/potato.jpg	Партнёрское растение: Картофель (здоровое растение)	t	0.5	2026-12-19 14:00:25.118329
24	raspberry-healthy	Малина (здоровое растение)	Raspberry	healthy	Raspberry healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=raspberry-healthy	/static/plants/raspberry.jpg	Партнёрское растение: Малина (здоровое растение)	t	0.5	2026-12-19 14:00:25.11834
25	soybean-healthy	Соя (здоровое растение)	Soybean	healthy	Soybean healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=soybean-healthy	/static/plants/soybean.jpg	Партнёрское растение: Соя (здоровое растение)	t	0.5	2026-12-19 14:00:25.118352
26	squash-powdery-mildew	Тыква: мучнистая роса	Squash	Powdery mildew	Squash Powdery mildew	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=squash-powdery-mildew	/static/plants/squash.jpg	Партнёрское растение: Тыква: мучнистая роса	t	0.5	2026-12-19 14:00:25.118363
27	strawberry-leaf-scorch	Клубника: ожог листьев	Strawberry	Leaf scorch	Strawberry Leaf scorch	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=strawberry-leaf-scorch	/static/plants/strawberry.jpg	Партнёрское растение: Клубника: ожог листьев	t	0.5	2026-12-19 14:00:25.118374
28	strawberry-healthy	Клубника (здоровое растение)	Strawberry	healthy	Strawberry healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=strawberry-healthy	/static/plants/strawberry.jpg	Партнёрское растение: Клубника (здоровое растение)	t	0.5	2026-12-19 14:00:25.118434
29	tomato-bacterial-spot	Томат: бактериальная пятнистость	Tomato	Bacterial spot	Tomato Bacterial spot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-bacterial-spot	/static/plants/tomato.jpg	Партнёрское растение: Томат: бактериальная пятнистость	t	0.5	2026-12-19 14:00:25.118449
30	tomato-early-blight	Томат: альтернариоз	Tomato	Early blight	Tomato Early blight	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-early-blight	/static/plants/tomato.jpg	Партнёрское растение: Томат: альтернариоз	t	0.5	2026-12-19 14:00:25.118462
31	tomato-late-blight	Томат: фитофтороз	Tomato	Late blight	Tomato Late blight	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-late-blight	/static/plants/tomato.jpg	Партнёрское растение: Томат: фитофтороз	t	0.5	2026-12-19 14:00:25.118474
32	tomato-leaf-mold	Томат: бурая пятнистость	Tomato	Leaf Mold	Tomato Leaf Mold	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-leaf-mold	/static/plants/tomato.jpg	Партнёрское растение: Томат: бурая пятнистость	t	0.5	2026-12-19 14:00:25.118486
33	tomato-septoria-leaf-spot	Томат: септориоз	Tomato	Septoria leaf spot	Tomato Septoria leaf spot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-septoria-leaf-spot	/static/plants/tomato.jpg	Партнёрское растение: Томат: септориоз	t	0.5	2026-12-19 14:00:25.118497
34	tomato-spider-mites-two-spotted-spider-mite	Томат: паутинный клещ	Tomato	Spider mites Two-spotted spider mite	Tomato Spider mites Two-spotted spider mite	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-spider-mites-two-spotted-spider-mite	/static/plants/tomato.jpg	Партнёрское растение: Томат: паутинный клещ	t	0.5	2026-12-19 14:00:25.11851
35	tomato-target-spot	Томат: бурая пятнистость	Tomato	Target Spot	Tomato Target Spot	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-target-spot	/static/plants/tomato.jpg	Партнёрское растение: Томат: бурая пятнистость	t	0.5	2026-12-19 14:00:25.118521
36	tomato-tomato-yellow-leaf-curl-virus	Томат: вирус жёлтой курчавости	Tomato	Tomato Yellow Leaf Curl Virus	Tomato Tomato Yellow Leaf Curl Virus	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-tomato-yellow-leaf-curl-virus	/static/plants/tomato.jpg	Партнёрское растение: Томат: вирус жёлтой курчавости	t	0.5	2026-12-19 14:00:25.118532
37	tomato-tomato-mosaic-virus	Томат: вирус мозаики	Tomato	Tomato mosaic virus	Tomato Tomato mosaic virus	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-tomato-mosaic-virus	/static/plants/tomato.jpg	Партнёрское растение: Томат: вирус мозаики	t	0.5	2026-12-19 14:00:25.118544
38	tomato-healthy	Томат (здоровое растение)	Tomato	healthy	Tomato healthy	{"light": "bright_indirect", "watering": "moderate"}	GreenPartner	/plant-shop?plant=tomato-healthy	/static/plants/tomato.jpg	Партнёрское растение: Томат (здоровое растение)	t	0.5	2026-12-19 14:00:25.118558
\.


--
-- Data for Name: rate_limit_logs; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.rate_limit_logs (id, user_id, action, "timestamp", blocked) FROM stdin;
\.


--
-- Data for Name: recommendation_feedback; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.recommendation_feedback (id, user_id, session_id, item_type, item_id, feedback, algorithm, ab_variant, request_id, context, created_at) FROM stdin;
\.


--
-- Data for Name: recommendation_impressions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.recommendation_impressions (id, user_id, session_id, ab_variant, request_id, payload, created_at) FROM stdin;
1	1	1a5e63ca-0522-403c-ad10-b7ce15b829a2	cb	5	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 14:00:25.690108
2	1	02ed2135-24fc-40fd-a1a5-90327e61363c	cb	4	{"counts": {"plants": 8, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 15:35:58.736061
3	1	a6121f22-2a2b-40a0-88e8-b6ad468978ea	cb	4	{"counts": {"plants": 8, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 16:56:23.617464
4	3	9b4422c1-d605-41fe-9b35-f162485b274f	cf	\N	{"counts": {"plants": 8, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 17:10:48.408152
5	1	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	4	{"counts": {"plants": 6, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 17:57:02.614988
6	1	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	5	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 18:01:00.96176
7	2	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	4	{"counts": {"plants": 6, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 18:05:51.403936
8	1	9f837bfe-8d16-4d32-8449-d0723b45f05e	cb	4	{"counts": {"plants": 8, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 18:15:02.64875
9	1	20c4ad2c-50fd-409e-bd5a-10049b5cb7e9	cb	3	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 0}}	2026-12-19 18:30:19.06687
10	1	4221c0dc-e295-42fc-9126-9324f16bd512	cb	3	{"counts": {"plants": 8, "treatments": 1, "experts": 2, "checklists": 0}}	2026-12-19 18:33:12.747953
11	1	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	6	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 20:29:59.672006
12	2	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	6	{"counts": {"plants": 6, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 20:43:01.131597
13	1	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	7	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 21:08:50.620625
14	2	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	7	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 21:15:24.939726
15	1	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	8	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 21:54:51.966248
16	2	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	8	{"counts": {"plants": 6, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 21:55:40.552452
17	1	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	9	{"counts": {"plants": 6, "treatments": 1, "experts": 2, "checklists": 3}}	2026-12-19 21:57:30.842235
18	2	a4c2a6d3-a579-4faa-b896-2eb8349c5a71	cb	9	{"counts": {"plants": 6, "treatments": 0, "experts": 2, "checklists": 0}}	2026-12-19 21:58:30.718514
\.


--
-- Data for Name: recommendation_interactions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.recommendation_interactions (id, user_id, item_id, item_type, weight, event_time, request_id, meta) FROM stdin;
\.


--
-- Data for Name: recovery_trackers; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.recovery_trackers (id, diagnosis_id, client_id, scheduled_date, status, follow_up_photos, created_at, updated_at) FROM stdin;
1	1	1	2026-11-11 15:10:00	pending	[]	2026-10-28 15:10:00	2026-10-28 15:10:00
2	2	1	2027-01-02 13:23:58.701171	completed	[]	2026-12-19 13:23:58.70123	2026-12-19 13:26:15.95984
\.


--
-- Data for Name: referral_clicks; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.referral_clicks (id, referral_code, referrer_id, ip_address, user_agent, converted, converted_user_id, created_at) FROM stdin;
\.


--
-- Data for Name: referral_profiles; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.referral_profiles (id, user_id, referrer_id, referral_code, bonus_balance, total_earned, total_spent, total_clicks, total_conversions, is_active, commission_percent, created_at, updated_at) FROM stdin;
4	3	\N	661bc1598585	0.00	0.00	0.00	0	0	t	10	2026-12-19 17:10:31.924703	2026-12-19 17:10:31.983201
5	8	\N	0d8b04f5f508	0.00	0.00	0.00	0	0	t	10	2026-12-19 21:00:01.283893	2026-12-19 21:00:01.295456
\.


--
-- Data for Name: request_photos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.request_photos (id, diagnostic_request_id, s3_url, thumbnail_url, is_main, uploaded_at, ml_status, primary_diseases, analysis_report) FROM stdin;
1	4	s3://plant-uploads/raw/requests/1/bd39dffe9f834c0ea1c6bb20a180caec_005a2c1f-4e15-49e4-9e5c-61dc3ecf9708___RS_Late.B 5096_flipLR.JPG	\N	t	2026-12-19 13:27:13.208366	pending	\N	\N
2	4	s3://plant-uploads/raw/requests/1/844c9b65c9194e2695fe5b6d4b24105a_leaf.jpg	http://localhost:9000/plant-uploads/thumbnails/requests/4/tmp21txvrtd_thumb.jpg	f	2026-12-19 15:16:07.81147	done	["Tomato Late blight"]	Результаты анализа с использованием нейронной сети:\n\n• Tomato Late blight: 92.88% уверенности\n• Corn (maize) Common rust: 2.79% уверенности\n• Apple Cedar apple rust: 2.29% уверенности\n\nУсловия содержания:\n  - Освещение: Яркий прямой свет\n  - Полив: не указано\n  - Грунт: не указано
3	6	s3://plant-uploads/raw/requests/1/40356aae0347407a8b1b95a08170bb24_images.jpeg	http://localhost:9000/plant-uploads/thumbnails/requests/6/tmpl_mqvz7l_thumb.jpg	t	2026-12-19 20:31:06.68091	done	["Strawberry Leaf scorch"]	Результаты анализа с использованием нейронной сети:\n\n• Strawberry Leaf scorch: 50.24% уверенности\n• Corn (maize) Common rust: 25.52% уверенности\n• Potato Early blight: 19.61% уверенности\n\nУсловия содержания:\n  - Освещение: Тень\n  - Полив: не указано\n  - Грунт: не указано
4	6	s3://plant-uploads/raw/requests/1/02537f7fae5748df88b6daeabc57a9cb_rgba.png	http://localhost:9000/plant-uploads/thumbnails/requests/6/tmpx04fbxfz_thumb.jpg	f	2026-12-19 20:43:02.28833	done	["Strawberry Leaf scorch"]	Результаты анализа с использованием нейронной сети:\n\n• Strawberry Leaf scorch: 61.90% уверенности\n• Corn (maize) Northern Leaf Blight: 20.42% уверенности\n• Corn (maize) Common rust: 12.09% уверенности\n\nУсловия содержания:\n  - Освещение: Тень\n  - Полив: не указано\n  - Грунт: не указано
6	8	s3://plant-uploads/raw/requests/1/b28ebc9464cc4c09abfa250a965fdf26_images.jpeg	http://localhost:9000/plant-uploads/thumbnails/requests/8/tmp1pgr8zkh_thumb.jpg	t	2026-12-19 21:54:52.749014	done	["Strawberry Leaf scorch"]	Результаты анализа с использованием нейронной сети:\n\n• Strawberry Leaf scorch: 50.24% уверенности\n• Corn (maize) Common rust: 25.52% уверенности\n• Potato Early blight: 19.61% уверенности\n\nУсловия содержания:\n  - Освещение: Яркий прямой свет\n  - Полив: Обильный, 2-3 раза в неделю\n  - Грунт: Универсальный
7	9	s3://plant-uploads/raw/requests/1/3da11d6e3a44423ca27a23dd9c8958cf_test.jpeg	http://localhost:9000/plant-uploads/thumbnails/requests/9/tmp383a8406_thumb.jpg	t	2026-12-19 21:57:53.042248	done	["Strawberry Leaf scorch"]	Результаты анализа с использованием нейронной сети:\n\n• Strawberry Leaf scorch: 93.73% уверенности\n• Tomato Septoria leaf spot: 2.51% уверенности\n• Corn (maize) Common rust: 1.77% уверенности
5	7	s3://plant-uploads/raw/requests/1/0119184826d241488f2da9d36a94dd43_images.jpeg	http://localhost:9000/plant-uploads/thumbnails/requests/7/tmpcspc34s__thumb.jpg	t	2026-12-19 21:09:15.332062	done	["Strawberry Leaf scorch"]	Результаты анализа с использованием нейронной сети:\n\n• Strawberry Leaf scorch: 50.24% уверенности\n• Corn (maize) Common rust: 25.52% уверенности\n• Potato Early blight: 19.61% уверенности\n\nУсловия содержания:\n  - Освещение: Тень\n  - Полив: не указано\n  - Грунт: не указано
\.


--
-- Data for Name: requests; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.requests (id, client_id, status, description, care_conditions, payment_status, created_at, updated_at) FROM stdin;
1	1	new	Листья комнатного растения желтеют по краям, прошу посмотреть.	{"soil": "Универсальный", "light": "Полутень", "watering": "Умеренный, 1 раз в неделю"}	unpaid	2026-10-26 12:30:00	2026-10-26 12:30:00
2	1	diagnosed	У моего томата появились на листьях бурые пятна, не могу понять, что с этим делать	{"soil": "Универсальный", "light": "Яркий прямой свет", "watering": "Умеренный, 1 раз в неделю"}	paid	2026-10-28 14:40:00	2026-10-28 15:10:00
3	1	closed	На листьях яблони появились тёмные пятна, листья скручиваются	{"soil": "Универсальный", "light": "Полутень", "watering": "Умеренный, 1 раз в неделю"}	paid	2026-12-19 13:22:50.085571	2026-12-19 13:26:15.9793
4	1	new	Пятна на листьях томата	{"light": "Яркий прямой свет"}	unpaid	2026-12-19 13:26:39.908941	2026-12-19 13:26:39.908968
5	1	new	test	{}	unpaid	2026-12-19 13:59:46.191925	2026-12-19 13:59:46.191948
6	1	new	Тест	{"light": "Тень"}	unpaid	2026-12-19 20:29:37.089197	2026-12-19 20:29:37.171488
7	1	new	Тест	{"light": "Тень"}	unpaid	2026-12-19 20:29:42.205427	2026-12-19 20:29:42.238401
8	1	new	final Test	{"soil": "Универсальный", "light": "Яркий прямой свет", "watering": "Обильный, 2-3 раза в неделю"}	unpaid	2026-12-19 21:54:18.554187	2026-12-19 21:54:18.554211
9	1	new	final_potato	{}	unpaid	2026-12-19 21:57:28.365324	2026-12-19 21:57:28.365337
\.


--
-- Data for Name: satellite_fields; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.satellite_fields (id, user_id, name, geometry, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: satellite_reports; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.satellite_reports (id, user_id, field_id, culture, symptoms, text, lat, lng, photo_path, status, expert_id, request_id, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: satellite_scans; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.satellite_scans (id, field_id, ndvi, ndre, evi, cloud_cover, risk_level, scan_date, created_at) FROM stdin;
\.


--
-- Data for Name: satellite_weather; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.satellite_weather (id, field_id, temperature, precipitation, humidity, wind_speed, recorded_at) FROM stdin;
\.


--
-- Data for Name: telegram_integrations; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.telegram_integrations (id, user_id, chat_id, is_active, verification_code, verification_expires_at, created_at, verified_at, updated_at, notifications_sent, notifications_failed, last_notification_at) FROM stdin;
\.


--
-- Data for Name: transactions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.transactions (id, expert_id, request_id, amount, type, status, created_at) FROM stdin;
\.


--
-- Data for Name: treatment_checklists; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.treatment_checklists (id, title, disease_label, species, steps, context_tags, success_rate, source_cases, is_active, created_at) FROM stdin;
1	Лечение: Фитофтороз	Фитофтороз	general	[{"order": 1, "text": "\\u0414\\u0438\\u0430\\u0433\\u043d\\u043e\\u0441\\u0442\\u0438\\u043a\\u0430 \\u043f\\u043e\\u0434\\u0442\\u0432\\u0435\\u0440\\u0436\\u0434\\u0435\\u043d\\u0430"}, {"order": 2, "text": "\\u0423\\u0434\\u0430\\u043b\\u0438\\u0442\\u044c \\u043f\\u043e\\u0440\\u0430\\u0436\\u0451\\u043d\\u043d\\u044b\\u0435 \\u043b\\u0438\\u0441\\u0442\\u044c\\u044f, \\u043e\\u0431\\u0440\\u0430\\u0431\\u043e\\u0442\\u0430\\u0442\\u044c \\u0444\\u0443\\u043d\\u0433\\u0438\\u0446\\u0438\\u0434\\u0430\\u043c\\u0438 (\\u00ab\\u0424\\u0438\\u0442\\u043e\\u0441\\u043f\\u043e\\u0440\\u0438\\u043d\\u00bb, \\u00ab\\u0420\\u0438\\u0434\\u043e\\u043c\\u0438\\u043b \\u0413\\u043e\\u043b\\u0434\\u00bb), \\u043f\\u043e\\u0432\\u0442\\u043e\\u0440\\u0438\\u0442\\u044c \\u0447\\u0435\\u0440\\u0435\\u0437 7\\u201310 \\u0434\\u043d\\u0435\\u0439, \\u043f\\u043e\\u043b\\u0438\\u0432\\u0430\\u0442\\u044c \\u043f\\u043e\\u0434 \\u043a\\u043e\\u0440\\u0435\\u043d\\u044c."}]	["general"]	0.7	5	t	2026-12-19 14:00:25.233514
2	Лечение: Мучнистая роса	Мучнистая роса	general	[{"order": 1, "text": "\\u0414\\u0438\\u0430\\u0433\\u043d\\u043e\\u0441\\u0442\\u0438\\u043a\\u0430 \\u043f\\u043e\\u0434\\u0442\\u0432\\u0435\\u0440\\u0436\\u0434\\u0435\\u043d\\u0430"}, {"order": 2, "text": "\\u041e\\u0431\\u0440\\u0430\\u0431\\u043e\\u0442\\u0430\\u0442\\u044c \\u0441\\u0435\\u0440\\u043e\\u0441\\u043e\\u0434\\u0435\\u0440\\u0436\\u0430\\u0449\\u0438\\u043c\\u0438 \\u043f\\u0440\\u0435\\u043f\\u0430\\u0440\\u0430\\u0442\\u0430\\u043c\\u0438 \\u0438\\u043b\\u0438 \\u0431\\u0438\\u043e\\u0444\\u0443\\u043d\\u0433\\u0438\\u0446\\u0438\\u0434\\u0430\\u043c\\u0438, \\u043f\\u0440\\u043e\\u0432\\u0435\\u0442\\u0440\\u0438\\u0432\\u0430\\u0442\\u044c \\u043f\\u043e\\u0441\\u0430\\u0434\\u043a\\u0438, \\u043d\\u0435 \\u0437\\u0430\\u0433\\u0443\\u0449\\u0430\\u0442\\u044c."}]	["general"]	0.7	5	t	2026-12-19 14:00:25.233546
3	Лечение: Альтернариоз	Альтернариоз	general	[{"order": 1, "text": "\\u0414\\u0438\\u0430\\u0433\\u043d\\u043e\\u0441\\u0442\\u0438\\u043a\\u0430 \\u043f\\u043e\\u0434\\u0442\\u0432\\u0435\\u0440\\u0436\\u0434\\u0435\\u043d\\u0430"}, {"order": 2, "text": "\\u0423\\u0434\\u0430\\u043b\\u0438\\u0442\\u044c \\u0437\\u0430\\u0440\\u0430\\u0436\\u0451\\u043d\\u043d\\u044b\\u0435 \\u0447\\u0430\\u0441\\u0442\\u0438 \\u0440\\u0430\\u0441\\u0442\\u0435\\u043d\\u0438\\u044f, \\u043e\\u0431\\u0440\\u0430\\u0431\\u043e\\u0442\\u0430\\u0442\\u044c \\u043c\\u0435\\u0434\\u044c\\u0441\\u043e\\u0434\\u0435\\u0440\\u0436\\u0430\\u0449\\u0438\\u043c\\u0438 \\u0444\\u0443\\u043d\\u0433\\u0438\\u0446\\u0438\\u0434\\u0430\\u043c\\u0438, \\u0441\\u043e\\u0431\\u043b\\u044e\\u0434\\u0430\\u0442\\u044c \\u0441\\u0435\\u0432\\u043e\\u043e\\u0431\\u043e\\u0440\\u043e\\u0442."}]	["general"]	0.7	5	t	2026-12-19 14:00:25.233557
\.


--
-- Data for Name: treatment_histories; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.treatment_histories (id, diagnosis_id, client_id, tracker_id, comment, update_plan, created_at) FROM stdin;
\.


--
-- Data for Name: user_settings; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.user_settings (id, user_id, voice_notifications, text_notifications, quiet_hours_enabled, quiet_hours_start, quiet_hours_end, voice_language, voice_speed, notification_types, created_at, updated_at) FROM stdin;
1	1	f	t	f	22	8	ru	normal	{}	2026-10-26 12:00:00	2026-10-26 12:00:00
2	2	f	t	f	22	8	ru	normal	{}	2026-10-27 09:00:00	2026-10-27 09:00:00
3	3	f	t	f	22	8	ru	normal	{}	2026-10-25 10:00:00	2026-10-25 10:00:00
4	4	f	t	f	22	8	ru	normal	{}	2026-10-28 08:00:00	2026-10-28 08:00:00
\.


--
-- Data for Name: user_warnings; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.user_warnings (id, user_id, reason, moderator_id, created_at, expires_at, is_active) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.users (id, email, username, password_hash, role, is_verified, created_at, webhook_url, refresh_token, full_name, phone, avatar, bio, language, is_blocked, block_reason, blocked_at, is_muted, muted_until) FROM stdin;
2	expert@demo.by	expert	$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6	expert	t	2026-10-27 09:00:00	\N	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc5NzcxNzQ5OCwianRpIjoiM2MzNzVmYjItOWMyOC00MGJjLWI4M2ItYzVhNWU1Y2FmYzQ0IiwidHlwZSI6InJlZnJlc2giLCJzdWIiOiIyIiwibmJmIjoxNzk3NzE3NDk4LCJjc3JmIjoiOThkYTgzMjMtODdhNS00ZDgxLTlhMjAtYzNmYjJlNTE4YzcwIiwiZXhwIjoxODAwMzA5NDk4fQ.pr4-feTBTmws1-ELXFLysewhZsrkfkRc435SF0yvq2Q	Эксперт-агроном	\N	\N	\N	ru	f	\N	\N	f	\N
3	admin@demo.by	angeellya	$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6	admin	t	2026-10-25 10:00:00	\N	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc5NzcxNDA5NywianRpIjoiM2YxNDQ2MjYtMGU0NS00Y2ZlLWE1YjctOWFkYTVmMDQ1NDcyIiwidHlwZSI6InJlZnJlc2giLCJzdWIiOiIzIiwibmJmIjoxNzk3NzE0MDk3LCJjc3JmIjoiNDMyZDQ2ZGYtZmM2Ni00M2QzLWIyZmItZTFkZmY5YWI1NDJkIiwiZXhwIjoxODAwMzA2MDk3fQ.3U7ZXe8NCIeI9Cp_yS5wKQ5U8xEqeqjfRilnUcZ8Z7s	Администратор	\N	\N	\N	ru	f	\N	\N	f	\N
4	client2@demo.by	client2	$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6	expert	t	2026-10-28 08:00:00	\N	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc5NzcxMzYwNSwianRpIjoiMjBmMmM1ZTItMGVmYS00OGVlLTg5NmItNGE3YzIyYjk2NTk0IiwidHlwZSI6InJlZnJlc2giLCJzdWIiOiI0IiwibmJmIjoxNzk3NzEzNjA1LCJjc3JmIjoiN2EyODQyZDktZDliNC00ZGU3LWEyOTAtYWU4OTBmOTYxZDMzIiwiZXhwIjoxODAwMzA1NjA1fQ.3F-0-gWGz0RYr7emVqtjCZB1fbA6AkYX1yaUk2JFXSo	Второй клиент	\N	\N	\N	ru	f	\N	\N	f	\N
8	test@test.com	test	$2b$12$otiM8HsjBdbZmULUn0IiF.bjg9oxTzDTdOtJFK8WV9SHf5kFVF5qO	client	f	2026-12-19 20:58:39.155498	\N	\N	\N	\N	\N	\N	ru	f	\N	\N	f	\N
1	angelina@demo.by	ангелина	$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6	client	t	2026-10-26 12:00:00	\N	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc5NzcxNzQyNiwianRpIjoiNmQ0ZTAzYjUtOTk5OS00ZWRjLWI1MzQtMzQ1YzlhNzYwNDJjIiwidHlwZSI6InJlZnJlc2giLCJzdWIiOiIxIiwibmJmIjoxNzk3NzE3NDI2LCJjc3JmIjoiNThlYTA4MDAtYTg1Zi00NTBhLTgwMDgtMDBlNjg4ZWFkMzlkIiwiZXhwIjoxODAwMzA5NDI2fQ.dD3ETj_16V7G5ISCfeX78zetm19u_H4esrsrNGxP6YY	Ангелина	\N	\N	\N	ru	f	\N	\N	f	\N
\.


--
-- Data for Name: webhook_events; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.webhook_events (id, event_type, payload, url, attempts, max_attempts, next_retry_at, last_error, status, created_at, completed_at) FROM stdin;
\.


--
-- Data for Name: withdrawal_requests; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.withdrawal_requests (id, expert_id, amount, status, payment_details, created_at, processed_at, rejection_reason) FROM stdin;
\.


--
-- Name: bonus_transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.bonus_transactions_id_seq', 1, false);


--
-- Name: chat_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.chat_groups_id_seq', 1, false);


--
-- Name: chat_rooms_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.chat_rooms_id_seq', 2, true);


--
-- Name: complaints_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.complaints_id_seq', 1, false);


--
-- Name: diagnoses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.diagnoses_id_seq', 2, true);


--
-- Name: directory_diseases_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.directory_diseases_id_seq', 3, true);


--
-- Name: expert_applications_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.expert_applications_id_seq', 5, true);


--
-- Name: expert_balances_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.expert_balances_id_seq', 2, true);


--
-- Name: expert_ratings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.expert_ratings_id_seq', 1, true);


--
-- Name: expert_responses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.expert_responses_id_seq', 4, true);


--
-- Name: financial_transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.financial_transactions_id_seq', 4, true);


--
-- Name: messages_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.messages_id_seq', 7, true);


--
-- Name: ml_training_examples_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ml_training_examples_id_seq', 1, false);


--
-- Name: moderation_logs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.moderation_logs_id_seq', 1, false);


--
-- Name: moderation_rules_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.moderation_rules_id_seq', 1, false);


--
-- Name: notifications_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.notifications_id_seq', 30, true);


--
-- Name: partner_plants_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.partner_plants_id_seq', 38, true);


--
-- Name: rate_limit_logs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.rate_limit_logs_id_seq', 1, false);


--
-- Name: recommendation_feedback_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.recommendation_feedback_id_seq', 1, false);


--
-- Name: recommendation_impressions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.recommendation_impressions_id_seq', 18, true);


--
-- Name: recommendation_interactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.recommendation_interactions_id_seq', 1, false);


--
-- Name: recovery_trackers_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.recovery_trackers_id_seq', 2, true);


--
-- Name: referral_clicks_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.referral_clicks_id_seq', 1, false);


--
-- Name: referral_profiles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.referral_profiles_id_seq', 5, true);


--
-- Name: request_photos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.request_photos_id_seq', 7, true);


--
-- Name: requests_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.requests_id_seq', 9, true);


--
-- Name: satellite_fields_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.satellite_fields_id_seq', 1, false);


--
-- Name: satellite_reports_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.satellite_reports_id_seq', 1, false);


--
-- Name: satellite_scans_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.satellite_scans_id_seq', 1, false);


--
-- Name: satellite_weather_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.satellite_weather_id_seq', 1, false);


--
-- Name: telegram_integrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.telegram_integrations_id_seq', 1, false);


--
-- Name: transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.transactions_id_seq', 1, false);


--
-- Name: treatment_checklists_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.treatment_checklists_id_seq', 3, true);


--
-- Name: treatment_histories_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.treatment_histories_id_seq', 1, false);


--
-- Name: user_settings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.user_settings_id_seq', 4, true);


--
-- Name: user_warnings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.user_warnings_id_seq', 1, false);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.users_id_seq', 9, true);


--
-- Name: webhook_events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.webhook_events_id_seq', 1, false);


--
-- Name: withdrawal_requests_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.withdrawal_requests_id_seq', 1, true);


--
-- Name: bonus_transactions bonus_transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bonus_transactions
    ADD CONSTRAINT bonus_transactions_pkey PRIMARY KEY (id);


--
-- Name: chat_groups chat_groups_group_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_groups
    ADD CONSTRAINT chat_groups_group_id_key UNIQUE (group_id);


--
-- Name: chat_groups chat_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_groups
    ADD CONSTRAINT chat_groups_pkey PRIMARY KEY (id);


--
-- Name: chat_rooms chat_rooms_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms
    ADD CONSTRAINT chat_rooms_pkey PRIMARY KEY (id);


--
-- Name: chat_rooms chat_rooms_request_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms
    ADD CONSTRAINT chat_rooms_request_id_key UNIQUE (request_id);


--
-- Name: complaints complaints_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.complaints
    ADD CONSTRAINT complaints_pkey PRIMARY KEY (id);


--
-- Name: crdt_documents crdt_documents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_documents
    ADD CONSTRAINT crdt_documents_pkey PRIMARY KEY (id);


--
-- Name: crdt_operations crdt_operations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_operations
    ADD CONSTRAINT crdt_operations_pkey PRIMARY KEY (id);


--
-- Name: diagnoses diagnoses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.diagnoses
    ADD CONSTRAINT diagnoses_pkey PRIMARY KEY (id);


--
-- Name: diagnoses diagnoses_qr_token_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.diagnoses
    ADD CONSTRAINT diagnoses_qr_token_key UNIQUE (qr_token);


--
-- Name: diagnoses diagnoses_request_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.diagnoses
    ADD CONSTRAINT diagnoses_request_id_key UNIQUE (request_id);


--
-- Name: directory_diseases directory_diseases_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.directory_diseases
    ADD CONSTRAINT directory_diseases_name_key UNIQUE (name);


--
-- Name: directory_diseases directory_diseases_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.directory_diseases
    ADD CONSTRAINT directory_diseases_pkey PRIMARY KEY (id);


--
-- Name: expert_applications expert_applications_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_applications
    ADD CONSTRAINT expert_applications_pkey PRIMARY KEY (id);


--
-- Name: expert_balances expert_balances_expert_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_balances
    ADD CONSTRAINT expert_balances_expert_id_key UNIQUE (expert_id);


--
-- Name: expert_balances expert_balances_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_balances
    ADD CONSTRAINT expert_balances_pkey PRIMARY KEY (id);


--
-- Name: expert_ratings expert_ratings_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_ratings
    ADD CONSTRAINT expert_ratings_pkey PRIMARY KEY (id);


--
-- Name: expert_ratings expert_ratings_request_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_ratings
    ADD CONSTRAINT expert_ratings_request_id_key UNIQUE (request_id);


--
-- Name: expert_responses expert_responses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_responses
    ADD CONSTRAINT expert_responses_pkey PRIMARY KEY (id);


--
-- Name: financial_transactions financial_transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.financial_transactions
    ADD CONSTRAINT financial_transactions_pkey PRIMARY KEY (id);


--
-- Name: idempotency_keys idempotency_keys_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.idempotency_keys
    ADD CONSTRAINT idempotency_keys_pkey PRIMARY KEY (key);


--
-- Name: messages messages_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_pkey PRIMARY KEY (id);


--
-- Name: ml_training_examples ml_training_examples_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ml_training_examples
    ADD CONSTRAINT ml_training_examples_pkey PRIMARY KEY (id);


--
-- Name: moderation_logs moderation_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_logs
    ADD CONSTRAINT moderation_logs_pkey PRIMARY KEY (id);


--
-- Name: moderation_rules moderation_rules_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_rules
    ADD CONSTRAINT moderation_rules_pkey PRIMARY KEY (id);


--
-- Name: notifications notifications_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_pkey PRIMARY KEY (id);


--
-- Name: partner_plants partner_plants_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.partner_plants
    ADD CONSTRAINT partner_plants_pkey PRIMARY KEY (id);


--
-- Name: rate_limit_logs rate_limit_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.rate_limit_logs
    ADD CONSTRAINT rate_limit_logs_pkey PRIMARY KEY (id);


--
-- Name: recommendation_feedback recommendation_feedback_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_feedback
    ADD CONSTRAINT recommendation_feedback_pkey PRIMARY KEY (id);


--
-- Name: recommendation_impressions recommendation_impressions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_impressions
    ADD CONSTRAINT recommendation_impressions_pkey PRIMARY KEY (id);


--
-- Name: recommendation_interactions recommendation_interactions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_interactions
    ADD CONSTRAINT recommendation_interactions_pkey PRIMARY KEY (id);


--
-- Name: recovery_trackers recovery_trackers_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recovery_trackers
    ADD CONSTRAINT recovery_trackers_pkey PRIMARY KEY (id);


--
-- Name: referral_clicks referral_clicks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_clicks
    ADD CONSTRAINT referral_clicks_pkey PRIMARY KEY (id);


--
-- Name: referral_profiles referral_profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_profiles
    ADD CONSTRAINT referral_profiles_pkey PRIMARY KEY (id);


--
-- Name: referral_profiles referral_profiles_user_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_profiles
    ADD CONSTRAINT referral_profiles_user_id_key UNIQUE (user_id);


--
-- Name: request_photos request_photos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.request_photos
    ADD CONSTRAINT request_photos_pkey PRIMARY KEY (id);


--
-- Name: requests requests_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.requests
    ADD CONSTRAINT requests_pkey PRIMARY KEY (id);


--
-- Name: satellite_fields satellite_fields_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_fields
    ADD CONSTRAINT satellite_fields_pkey PRIMARY KEY (id);


--
-- Name: satellite_reports satellite_reports_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_reports
    ADD CONSTRAINT satellite_reports_pkey PRIMARY KEY (id);


--
-- Name: satellite_scans satellite_scans_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_scans
    ADD CONSTRAINT satellite_scans_pkey PRIMARY KEY (id);


--
-- Name: satellite_weather satellite_weather_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_weather
    ADD CONSTRAINT satellite_weather_pkey PRIMARY KEY (id);


--
-- Name: telegram_integrations telegram_integrations_chat_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telegram_integrations
    ADD CONSTRAINT telegram_integrations_chat_id_key UNIQUE (chat_id);


--
-- Name: telegram_integrations telegram_integrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telegram_integrations
    ADD CONSTRAINT telegram_integrations_pkey PRIMARY KEY (id);


--
-- Name: telegram_integrations telegram_integrations_user_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telegram_integrations
    ADD CONSTRAINT telegram_integrations_user_id_key UNIQUE (user_id);


--
-- Name: transactions transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_pkey PRIMARY KEY (id);


--
-- Name: treatment_checklists treatment_checklists_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_checklists
    ADD CONSTRAINT treatment_checklists_pkey PRIMARY KEY (id);


--
-- Name: treatment_histories treatment_histories_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_histories
    ADD CONSTRAINT treatment_histories_pkey PRIMARY KEY (id);


--
-- Name: crdt_documents uq_crdt_doc_type_scope; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_documents
    ADD CONSTRAINT uq_crdt_doc_type_scope UNIQUE (doc_type, scope_key);


--
-- Name: crdt_operations uq_crdt_op_replica; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_operations
    ADD CONSTRAINT uq_crdt_op_replica UNIQUE (document_id, node_id, lamport, field_key);


--
-- Name: user_settings user_settings_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_settings
    ADD CONSTRAINT user_settings_pkey PRIMARY KEY (id);


--
-- Name: user_settings user_settings_user_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_settings
    ADD CONSTRAINT user_settings_user_id_key UNIQUE (user_id);


--
-- Name: user_warnings user_warnings_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_warnings
    ADD CONSTRAINT user_warnings_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: webhook_events webhook_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.webhook_events
    ADD CONSTRAINT webhook_events_pkey PRIMARY KEY (id);


--
-- Name: withdrawal_requests withdrawal_requests_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.withdrawal_requests
    ADD CONSTRAINT withdrawal_requests_pkey PRIMARY KEY (id);


--
-- Name: idx_chat_rooms_client; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_chat_rooms_client ON public.chat_rooms USING btree (client_id);


--
-- Name: idx_chat_rooms_expert; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_chat_rooms_expert ON public.chat_rooms USING btree (expert_id);


--
-- Name: idx_chat_rooms_request; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_chat_rooms_request ON public.chat_rooms USING btree (request_id);


--
-- Name: idx_chat_rooms_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_chat_rooms_status ON public.chat_rooms USING btree (status);


--
-- Name: idx_chat_rooms_updated; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_chat_rooms_updated ON public.chat_rooms USING btree (updated_at);


--
-- Name: idx_messages_created; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_messages_created ON public.messages USING btree (created_at);


--
-- Name: idx_messages_room; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_messages_room ON public.messages USING btree (room_id);


--
-- Name: idx_messages_room_created; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_messages_room_created ON public.messages USING btree (room_id, created_at);


--
-- Name: idx_messages_sender; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_messages_sender ON public.messages USING btree (sender_id);


--
-- Name: ix_complaints_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_complaints_status ON public.complaints USING btree (status);


--
-- Name: ix_crdt_documents_doc_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_documents_doc_type ON public.crdt_documents USING btree (doc_type);


--
-- Name: ix_crdt_documents_owner_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_documents_owner_id ON public.crdt_documents USING btree (owner_id);


--
-- Name: ix_crdt_documents_request_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_documents_request_id ON public.crdt_documents USING btree (request_id);


--
-- Name: ix_crdt_documents_scope_key; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_documents_scope_key ON public.crdt_documents USING btree (scope_key);


--
-- Name: ix_crdt_operations_actor_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_operations_actor_id ON public.crdt_operations USING btree (actor_id);


--
-- Name: ix_crdt_operations_document_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_operations_document_id ON public.crdt_operations USING btree (document_id);


--
-- Name: ix_crdt_ops_doc_lamport; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_crdt_ops_doc_lamport ON public.crdt_operations USING btree (document_id, lamport);


--
-- Name: ix_diagnoses_expert_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_diagnoses_expert_id ON public.diagnoses USING btree (expert_id);


--
-- Name: ix_expert_ratings_expert_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_expert_ratings_expert_id ON public.expert_ratings USING btree (expert_id);


--
-- Name: ix_idempotency_keys_created_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_idempotency_keys_created_at ON public.idempotency_keys USING btree (created_at);


--
-- Name: ix_idempotency_keys_expires_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_idempotency_keys_expires_at ON public.idempotency_keys USING btree (expires_at);


--
-- Name: ix_messages_created_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_messages_created_at ON public.messages USING btree (created_at);


--
-- Name: ix_ml_training_examples_ai_top_prediction; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_ai_top_prediction ON public.ml_training_examples USING btree (ai_top_prediction);


--
-- Name: ix_ml_training_examples_diagnosis_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_diagnosis_id ON public.ml_training_examples USING btree (diagnosis_id);


--
-- Name: ix_ml_training_examples_expert_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_expert_id ON public.ml_training_examples USING btree (expert_id);


--
-- Name: ix_ml_training_examples_expert_label; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_expert_label ON public.ml_training_examples USING btree (expert_label);


--
-- Name: ix_ml_training_examples_photo_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_photo_id ON public.ml_training_examples USING btree (photo_id);


--
-- Name: ix_ml_training_examples_request_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_request_id ON public.ml_training_examples USING btree (request_id);


--
-- Name: ix_ml_training_examples_trained_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_trained_at ON public.ml_training_examples USING btree (trained_at);


--
-- Name: ix_ml_training_examples_was_corrected; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_ml_training_examples_was_corrected ON public.ml_training_examples USING btree (was_corrected);


--
-- Name: ix_notifications_is_read; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_is_read ON public.notifications USING btree (is_read);


--
-- Name: ix_notifications_notification_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_notification_type ON public.notifications USING btree (notification_type);


--
-- Name: ix_notifications_to_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_notifications_to_user_id ON public.notifications USING btree (to_user_id);


--
-- Name: ix_partner_plants_disease_label; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_partner_plants_disease_label ON public.partner_plants USING btree (disease_label);


--
-- Name: ix_partner_plants_ml_class_label; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_partner_plants_ml_class_label ON public.partner_plants USING btree (ml_class_label);


--
-- Name: ix_partner_plants_slug; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_partner_plants_slug ON public.partner_plants USING btree (slug);


--
-- Name: ix_partner_plants_species; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_partner_plants_species ON public.partner_plants USING btree (species);


--
-- Name: ix_rate_limit_logs_timestamp; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_rate_limit_logs_timestamp ON public.rate_limit_logs USING btree ("timestamp");


--
-- Name: ix_recommendation_feedback_ab_variant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_feedback_ab_variant ON public.recommendation_feedback USING btree (ab_variant);


--
-- Name: ix_recommendation_feedback_item_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_feedback_item_type ON public.recommendation_feedback USING btree (item_type);


--
-- Name: ix_recommendation_feedback_request_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_feedback_request_id ON public.recommendation_feedback USING btree (request_id);


--
-- Name: ix_recommendation_feedback_session_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_feedback_session_id ON public.recommendation_feedback USING btree (session_id);


--
-- Name: ix_recommendation_impressions_ab_variant; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_impressions_ab_variant ON public.recommendation_impressions USING btree (ab_variant);


--
-- Name: ix_recommendation_impressions_request_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_impressions_request_id ON public.recommendation_impressions USING btree (request_id);


--
-- Name: ix_recommendation_impressions_session_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_impressions_session_id ON public.recommendation_impressions USING btree (session_id);


--
-- Name: ix_recommendation_impressions_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_impressions_user_id ON public.recommendation_impressions USING btree (user_id);


--
-- Name: ix_recommendation_interactions_event_time; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_interactions_event_time ON public.recommendation_interactions USING btree (event_time);


--
-- Name: ix_recommendation_interactions_item_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_interactions_item_id ON public.recommendation_interactions USING btree (item_id);


--
-- Name: ix_recommendation_interactions_item_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_interactions_item_type ON public.recommendation_interactions USING btree (item_type);


--
-- Name: ix_recommendation_interactions_user_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recommendation_interactions_user_id ON public.recommendation_interactions USING btree (user_id);


--
-- Name: ix_recovery_trackers_client_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recovery_trackers_client_id ON public.recovery_trackers USING btree (client_id);


--
-- Name: ix_recovery_trackers_diagnosis_id; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_recovery_trackers_diagnosis_id ON public.recovery_trackers USING btree (diagnosis_id);


--
-- Name: ix_recovery_trackers_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_recovery_trackers_status ON public.recovery_trackers USING btree (status);


--
-- Name: ix_referral_profiles_referral_code; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_referral_profiles_referral_code ON public.referral_profiles USING btree (referral_code);


--
-- Name: ix_request_photos_diagnostic_request_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_request_photos_diagnostic_request_id ON public.request_photos USING btree (diagnostic_request_id);


--
-- Name: ix_request_photos_is_main; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_request_photos_is_main ON public.request_photos USING btree (is_main);


--
-- Name: ix_request_photos_ml_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_request_photos_ml_status ON public.request_photos USING btree (ml_status);


--
-- Name: ix_request_photos_s3_url; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_request_photos_s3_url ON public.request_photos USING btree (s3_url);


--
-- Name: ix_requests_client_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_requests_client_id ON public.requests USING btree (client_id);


--
-- Name: ix_requests_payment_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_requests_payment_status ON public.requests USING btree (payment_status);


--
-- Name: ix_requests_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_requests_status ON public.requests USING btree (status);


--
-- Name: ix_satellite_reports_request_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_satellite_reports_request_id ON public.satellite_reports USING btree (request_id);


--
-- Name: ix_transactions_expert_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_transactions_expert_id ON public.transactions USING btree (expert_id);


--
-- Name: ix_transactions_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_transactions_status ON public.transactions USING btree (status);


--
-- Name: ix_transactions_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_transactions_type ON public.transactions USING btree (type);


--
-- Name: ix_treatment_checklists_disease_label; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_treatment_checklists_disease_label ON public.treatment_checklists USING btree (disease_label);


--
-- Name: ix_treatment_checklists_species; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_treatment_checklists_species ON public.treatment_checklists USING btree (species);


--
-- Name: ix_treatment_histories_client_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_treatment_histories_client_id ON public.treatment_histories USING btree (client_id);


--
-- Name: ix_treatment_histories_diagnosis_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_treatment_histories_diagnosis_id ON public.treatment_histories USING btree (diagnosis_id);


--
-- Name: ix_treatment_histories_tracker_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_treatment_histories_tracker_id ON public.treatment_histories USING btree (tracker_id);


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_username; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_users_username ON public.users USING btree (username);


--
-- Name: bonus_transactions bonus_transactions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bonus_transactions
    ADD CONSTRAINT bonus_transactions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: chat_groups chat_groups_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_groups
    ADD CONSTRAINT chat_groups_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.users(id);


--
-- Name: chat_groups chat_groups_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_groups
    ADD CONSTRAINT chat_groups_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id);


--
-- Name: chat_groups chat_groups_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_groups
    ADD CONSTRAINT chat_groups_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id);


--
-- Name: chat_rooms chat_rooms_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms
    ADD CONSTRAINT chat_rooms_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.users(id);


--
-- Name: chat_rooms chat_rooms_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms
    ADD CONSTRAINT chat_rooms_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id);


--
-- Name: chat_rooms chat_rooms_last_message_sender_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms
    ADD CONSTRAINT chat_rooms_last_message_sender_id_fkey FOREIGN KEY (last_message_sender_id) REFERENCES public.users(id);


--
-- Name: chat_rooms chat_rooms_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_rooms
    ADD CONSTRAINT chat_rooms_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id);


--
-- Name: complaints complaints_resolved_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.complaints
    ADD CONSTRAINT complaints_resolved_by_fkey FOREIGN KEY (resolved_by) REFERENCES public.users(id);


--
-- Name: complaints complaints_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.complaints
    ADD CONSTRAINT complaints_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: crdt_documents crdt_documents_owner_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_documents
    ADD CONSTRAINT crdt_documents_owner_id_fkey FOREIGN KEY (owner_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: crdt_documents crdt_documents_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_documents
    ADD CONSTRAINT crdt_documents_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE CASCADE;


--
-- Name: crdt_operations crdt_operations_document_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.crdt_operations
    ADD CONSTRAINT crdt_operations_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.crdt_documents(id) ON DELETE CASCADE;


--
-- Name: diagnoses diagnoses_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.diagnoses
    ADD CONSTRAINT diagnoses_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: diagnoses diagnoses_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.diagnoses
    ADD CONSTRAINT diagnoses_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE CASCADE;


--
-- Name: expert_applications expert_applications_admin_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_applications
    ADD CONSTRAINT expert_applications_admin_id_fkey FOREIGN KEY (admin_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: expert_applications expert_applications_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_applications
    ADD CONSTRAINT expert_applications_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: expert_balances expert_balances_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_balances
    ADD CONSTRAINT expert_balances_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id);


--
-- Name: expert_ratings expert_ratings_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_ratings
    ADD CONSTRAINT expert_ratings_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: expert_ratings expert_ratings_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_ratings
    ADD CONSTRAINT expert_ratings_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: expert_ratings expert_ratings_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_ratings
    ADD CONSTRAINT expert_ratings_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE CASCADE;


--
-- Name: expert_responses expert_responses_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_responses
    ADD CONSTRAINT expert_responses_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: expert_responses expert_responses_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.expert_responses
    ADD CONSTRAINT expert_responses_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE CASCADE;


--
-- Name: financial_transactions financial_transactions_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.financial_transactions
    ADD CONSTRAINT financial_transactions_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id);


--
-- Name: financial_transactions financial_transactions_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.financial_transactions
    ADD CONSTRAINT financial_transactions_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id);


--
-- Name: financial_transactions financial_transactions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.financial_transactions
    ADD CONSTRAINT financial_transactions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: messages messages_room_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_room_id_fkey FOREIGN KEY (room_id) REFERENCES public.chat_rooms(id);


--
-- Name: messages messages_sender_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.messages
    ADD CONSTRAINT messages_sender_id_fkey FOREIGN KEY (sender_id) REFERENCES public.users(id);


--
-- Name: ml_training_examples ml_training_examples_diagnosis_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ml_training_examples
    ADD CONSTRAINT ml_training_examples_diagnosis_id_fkey FOREIGN KEY (diagnosis_id) REFERENCES public.diagnoses(id) ON DELETE CASCADE;


--
-- Name: ml_training_examples ml_training_examples_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ml_training_examples
    ADD CONSTRAINT ml_training_examples_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: ml_training_examples ml_training_examples_photo_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ml_training_examples
    ADD CONSTRAINT ml_training_examples_photo_id_fkey FOREIGN KEY (photo_id) REFERENCES public.request_photos(id) ON DELETE CASCADE;


--
-- Name: ml_training_examples ml_training_examples_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ml_training_examples
    ADD CONSTRAINT ml_training_examples_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE CASCADE;


--
-- Name: moderation_logs moderation_logs_moderator_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_logs
    ADD CONSTRAINT moderation_logs_moderator_id_fkey FOREIGN KEY (moderator_id) REFERENCES public.users(id);


--
-- Name: moderation_logs moderation_logs_rule_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_logs
    ADD CONSTRAINT moderation_logs_rule_id_fkey FOREIGN KEY (rule_id) REFERENCES public.moderation_rules(id);


--
-- Name: moderation_logs moderation_logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_logs
    ADD CONSTRAINT moderation_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: moderation_rules moderation_rules_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.moderation_rules
    ADD CONSTRAINT moderation_rules_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: notifications notifications_from_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_from_user_id_fkey FOREIGN KEY (from_user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: notifications notifications_to_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications
    ADD CONSTRAINT notifications_to_user_id_fkey FOREIGN KEY (to_user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: rate_limit_logs rate_limit_logs_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.rate_limit_logs
    ADD CONSTRAINT rate_limit_logs_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: recommendation_feedback recommendation_feedback_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recommendation_feedback
    ADD CONSTRAINT recommendation_feedback_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE SET NULL;


--
-- Name: recovery_trackers recovery_trackers_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recovery_trackers
    ADD CONSTRAINT recovery_trackers_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: recovery_trackers recovery_trackers_diagnosis_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.recovery_trackers
    ADD CONSTRAINT recovery_trackers_diagnosis_id_fkey FOREIGN KEY (diagnosis_id) REFERENCES public.diagnoses(id) ON DELETE CASCADE;


--
-- Name: referral_clicks referral_clicks_converted_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_clicks
    ADD CONSTRAINT referral_clicks_converted_user_id_fkey FOREIGN KEY (converted_user_id) REFERENCES public.users(id);


--
-- Name: referral_clicks referral_clicks_referrer_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_clicks
    ADD CONSTRAINT referral_clicks_referrer_id_fkey FOREIGN KEY (referrer_id) REFERENCES public.users(id);


--
-- Name: referral_profiles referral_profiles_referrer_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_profiles
    ADD CONSTRAINT referral_profiles_referrer_id_fkey FOREIGN KEY (referrer_id) REFERENCES public.users(id);


--
-- Name: referral_profiles referral_profiles_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.referral_profiles
    ADD CONSTRAINT referral_profiles_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: request_photos request_photos_diagnostic_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.request_photos
    ADD CONSTRAINT request_photos_diagnostic_request_id_fkey FOREIGN KEY (diagnostic_request_id) REFERENCES public.requests(id) ON DELETE CASCADE;


--
-- Name: requests requests_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.requests
    ADD CONSTRAINT requests_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: satellite_fields satellite_fields_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_fields
    ADD CONSTRAINT satellite_fields_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: satellite_reports satellite_reports_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_reports
    ADD CONSTRAINT satellite_reports_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id);


--
-- Name: satellite_reports satellite_reports_field_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_reports
    ADD CONSTRAINT satellite_reports_field_id_fkey FOREIGN KEY (field_id) REFERENCES public.satellite_fields(id);


--
-- Name: satellite_reports satellite_reports_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_reports
    ADD CONSTRAINT satellite_reports_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE SET NULL;


--
-- Name: satellite_reports satellite_reports_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_reports
    ADD CONSTRAINT satellite_reports_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: satellite_scans satellite_scans_field_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_scans
    ADD CONSTRAINT satellite_scans_field_id_fkey FOREIGN KEY (field_id) REFERENCES public.satellite_fields(id);


--
-- Name: satellite_weather satellite_weather_field_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.satellite_weather
    ADD CONSTRAINT satellite_weather_field_id_fkey FOREIGN KEY (field_id) REFERENCES public.satellite_fields(id);


--
-- Name: telegram_integrations telegram_integrations_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.telegram_integrations
    ADD CONSTRAINT telegram_integrations_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: transactions transactions_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: transactions transactions_request_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transactions
    ADD CONSTRAINT transactions_request_id_fkey FOREIGN KEY (request_id) REFERENCES public.requests(id) ON DELETE SET NULL;


--
-- Name: treatment_histories treatment_histories_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_histories
    ADD CONSTRAINT treatment_histories_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: treatment_histories treatment_histories_diagnosis_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_histories
    ADD CONSTRAINT treatment_histories_diagnosis_id_fkey FOREIGN KEY (diagnosis_id) REFERENCES public.diagnoses(id) ON DELETE CASCADE;


--
-- Name: treatment_histories treatment_histories_tracker_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.treatment_histories
    ADD CONSTRAINT treatment_histories_tracker_id_fkey FOREIGN KEY (tracker_id) REFERENCES public.recovery_trackers(id) ON DELETE CASCADE;


--
-- Name: user_settings user_settings_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_settings
    ADD CONSTRAINT user_settings_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: user_warnings user_warnings_moderator_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_warnings
    ADD CONSTRAINT user_warnings_moderator_id_fkey FOREIGN KEY (moderator_id) REFERENCES public.users(id);


--
-- Name: user_warnings user_warnings_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_warnings
    ADD CONSTRAINT user_warnings_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: withdrawal_requests withdrawal_requests_expert_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.withdrawal_requests
    ADD CONSTRAINT withdrawal_requests_expert_id_fkey FOREIGN KEY (expert_id) REFERENCES public.users(id);


--
-- PostgreSQL database dump complete
--

\unrestrict KC5xkd8cVL0iHeZ58L5vffuxrO4gaZr7dk4tw2M4gOIQZetr8ebHwTgtdvpQFK0

