--
-- PostgreSQL database dump
--

\restrict T7gk7MFawmRwb1CtCFofazEjP1dO2GgyN5ZbeBqx9Gf4iOwLPfcuutLXpP91qjo

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.medication DROP CONSTRAINT IF EXISTS medication_pkey;
ALTER TABLE IF EXISTS public.medication ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS public.medication_id_seq;
DROP TABLE IF EXISTS public.medication;
SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: medication; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.medication (
    id integer NOT NULL,
    name character varying NOT NULL
);


--
-- Name: medication_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.medication_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: medication_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.medication_id_seq OWNED BY public.medication.id;


--
-- Name: medication id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.medication ALTER COLUMN id SET DEFAULT nextval('public.medication_id_seq'::regclass);


--
-- Data for Name: medication; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.medication (id, name) FROM stdin;
1	Paracetamol
\.


--
-- Name: medication_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.medication_id_seq', 1, true);


--
-- Name: medication medication_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.medication
    ADD CONSTRAINT medication_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict T7gk7MFawmRwb1CtCFofazEjP1dO2GgyN5ZbeBqx9Gf4iOwLPfcuutLXpP91qjo

