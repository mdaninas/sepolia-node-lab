--
-- PostgreSQL database dump
--

\restrict fmkVtqEugS70xhgchkq1mjz3tI81Po7v09fgfhYtpprLoOaCBeqHd9dZUjZPaFF

-- Dumped from database version 17.12 (Debian 17.12-1.pgdg13+1)
-- Dumped by pg_dump version 17.12 (Debian 17.12-1.pgdg13+1)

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: checkpoint; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.checkpoint (
    nama text NOT NULL,
    blok_akhir bigint NOT NULL
);


--
-- Name: transfers; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.transfers (
    block_number bigint NOT NULL,
    tx_hash text NOT NULL,
    log_index integer NOT NULL,
    dari text NOT NULL,
    ke text NOT NULL,
    jumlah numeric NOT NULL
);


--
-- Name: checkpoint checkpoint_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.checkpoint
    ADD CONSTRAINT checkpoint_pkey PRIMARY KEY (nama);


--
-- Name: transfers transfers_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.transfers
    ADD CONSTRAINT transfers_pkey PRIMARY KEY (tx_hash, log_index);


--
-- PostgreSQL database dump complete
--

\unrestrict fmkVtqEugS70xhgchkq1mjz3tI81Po7v09fgfhYtpprLoOaCBeqHd9dZUjZPaFF

