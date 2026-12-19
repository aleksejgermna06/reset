-- Detective for Plants — структура базы данных (PostgreSQL 14+)
-- Выгружена из актуальных моделей SQLAlchemy (pg_dump --schema-only): 42 таблицы.
-- Применение: psql -U postgres -d myapp -v ON_ERROR_STOP=1 -f database/schema.sql

--
-- PostgreSQL database dump
--


-- Dumped from database version 14.24 (Debian 14.24-1.pgdg13+2)
-- Dumped by pg_dump version 14.24 (Debian 14.24-1.pgdg13+2)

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
    note text,
    rejection_comment text,
    created_at timestamp without time zone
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


