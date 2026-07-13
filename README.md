# WhatsApp AI B2B Chatbot (Modular Architecture)

This repository contains a prototype for a B2B Software-as-a-Service (SaaS) WhatsApp chatbot. It integrates the WhatsApp HTTP API (WAHA) with Google Gemini Large Language Models (LLM) within a micro-modular architecture. The system is designed to automate customer interactions, process multimodal inputs (text and images), and operate efficiently within isolated Docker containers for scalability.

## System Objectives

The architecture is built to address the following use cases:
1. **Automated B2B Customer Service:** Provides real-time, context-aware responses to client inquiries using a natural, non-robotic tone based on local inventory data and business rules.
2. **Multimodal Computer Vision:** Processes and identifies product images sent by clients, cross-referencing them with the internal database for stock availability.
3. **Persistent State Management:** Utilizes relational databases (SQLite) to ensure chat history retention across server restarts and optimizes inventory querying.

---

# Directory Structure

The codebase strictly adheres to the Separation of Concerns (SoC) principle to ensure high maintainability and readability:

```text
proyek_waha/
├── .env                  # Environment variables and secrets (Ignored by Git)
├── docker-compose.yml    # WAHA infrastructure orchestration
├── main.py               # Orchestrator and Flask Webhook Router
├── setup_db.py           # SQLite initialization and CSV migration script
├── config/
│   └── profil_klien.json # Client business identity and closing rules
├── database/
│   ├── waha_saas.db      # Persistent SQLite database (Inventory & Sessions)
│   └── data_manager.py   # State management (SQL Query Execution)
└── core/
    ├── waha_client.py    # WhatsApp API integration (Messaging & Media)
    └── ai_koki.py        # LLM inference logic and API Load Balancer
```

# API Load Balancing (Multi-API System)

## The Problem: Rate Limiting

Third-party LLM providers enforce strict rate limits (quotas per minute). In a B2B SaaS environment where multiple clients may send concurrent messages, a single API key will quickly trigger `HTTP 429 (Too Many Requests)` errors, resulting in system downtime.

## The Solution: Round-Robin Rotation

The `core/ai_koki.py` module implements a built-in Round-Robin load balancer. It distributes incoming inference requests sequentially across multiple API keys, effectively multiplying your rate limit thresholds and ensuring high availability.

## Multi-Key Configuration:

Define multiple keys in your `.env` file, separated by commas (no spaces):

```bash
GEMINI_API_KEY=your_first_key_123,your_second_key_456,your_third_key_789
```

## Single-Key Fallback (Development Mode):
The system is dynamically designed to handle single-key environments gracefully. If you only have one API key (e.g., during local testing), you do not need to alter the source code. Simply provide the single key in the `.env ` file:

```bash
GEMINI_API_KEY=your_single_key_123
```

The rotation engine will detect the single key and continuously route all requests to it without raising any errors.

# Deployment Guide

The system consists of two primary nodes: The Messaging Infrastructure (Docker) and the Application Server (Python).

## Prerequisites
1. Docker Desktop installed and running.
2. Python 3.9 or higher installed.
3. `.env` file properly configured with valid credentials.

## Step 1: Database Initialization

Run the setup script to generate the SQLite database schemas and migrate the legacy CSV inventory:

```bash
python setup_db.py
```

## Step 2: Provisioning the Messaging Infrastructure

Initialize the WAHA container in detached mode. Run the following command in the project root:

```bash
docker-compose up -d
```

Note: Once the container is running, navigate to `http://localhost:3000` in your browser. Log in using the dashboard credentials specified in your `.env ` file to link your WhatsApp account via QR Code.

## Step 3: Initializing the Application Server

In a separate terminal block at the project root, start the Flask server:

```bash
python -u main.py
```

The server will initialize on port `5000`. The built-in Message Debouncing feature is now active, which will buffer incoming messages with a 4-second delay to reconstruct fragmented user inputs before dispatching them to the LLM.

# System Teardown & Maintenance

Stopping the Application Server: Focus the terminal running `main.py` and execute a keyboard interrupt `(Ctrl + C)`.

Halting the Infrastructure: Run `docker-compose stop` to gracefully stop the WAHA container without deleting its network configurations.

Hard Reset (Rebuilding): Run `docker-compose down`. This is mandatory if you have modified the `.env` or `docker-compose.yml` files. Client session data remains safely persisted within the Docker volume.