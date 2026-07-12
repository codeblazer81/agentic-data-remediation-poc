Welcome to your new dbt project!

## Agentic Data Remediation PoC Run Guide

This repository runs dbt models from Apache Airflow and triggers a remediation callback when dbt tests fail.

### Prerequisites

- Docker Desktop running on macOS
- A Snowflake account with a working database, schema, role, and warehouse
- A local dbt profile at `~/.dbt/profiles.yml`

### 1) Configure the dbt profile

Use the profile name expected by this project: `agentic_data_remediation_poc`.

```yaml
agentic_data_remediation_poc:
	target: dev
	outputs:
		dev:
			type: snowflake
			account: "<your_account_identifier>"
			user: "<your_username>"
			password: "<your_password>"
			role: "<your_role>"
			warehouse: "<your_warehouse>"
			database: "RAW_DB"
			schema: "<your_schema>"
			threads: 4
			client_session_keep_alive: false
```

### 2) Build and start Airflow

From the repository root:

```bash
docker compose build airflow-init
docker compose up -d --no-build
```

Open Airflow at `http://localhost:8080`.

- Username: `admin`
- Password: `admin`

### 3) Validate dbt inside the scheduler container

```bash
docker compose exec -T airflow-scheduler dbt --version
docker compose exec -T airflow-scheduler dbt debug --project-dir /opt/airflow/dbt/agentic_data_remediation_poc --profiles-dir /home/airflow/.dbt
```

### 4) Run the DAG

- In Airflow UI, unpause `dbt_remediation_dag`.
- Trigger a manual run.

Task order:

1. `run_dbt_models`
2. `test_dbt_models`

If `test_dbt_models` fails, the DAG invokes `trigger_langgraph_agent` and prints task context and traceback details to task logs.

### 5) Useful troubleshooting commands

```bash
docker compose ps
docker compose logs --no-color --tail=200 airflow-scheduler
docker compose exec -T airflow-scheduler airflow dags list-import-errors
docker compose exec -T airflow-scheduler airflow tasks states-for-dag-run dbt_remediation_dag <run_id>
```

### Using the starter project

Try running the following commands:
- dbt run
- dbt test


### Resources:
- Learn more about dbt [in the docs](https://docs.getdbt.com/docs/introduction)
- Check out [Discourse](https://discourse.getdbt.com/) for commonly asked questions and answers
- Join the [chat](https://community.getdbt.com/) on Slack for live discussions and support
- Find [dbt events](https://events.getdbt.com) near you
- Check out [the blog](https://blog.getdbt.com/) for the latest news on dbt's development and best practices
