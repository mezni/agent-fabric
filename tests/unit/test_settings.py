from agent_fabric.config.settings import Settings


def test_settings_load_environment_values():
    settings = Settings(
        _env_file=None,
        app_name="Agent Fabric Test",
        app_env="testing",
        app_debug=True,
        database_url="postgresql+psycopg://test:test@localhost/test",
        rabbitmq_url="amqp://guest:guest@localhost:5672/",
    )

    assert settings.app_name == "Agent Fabric Test"
    assert settings.app_env == "testing"
    assert settings.app_debug is True


def test_production_environment():
    settings = Settings(
        _env_file=None,
        app_env="production",
        database_url="postgresql+psycopg://test:test@localhost/test",
        rabbitmq_url="amqp://guest:guest@localhost:5672/",
    )

    assert settings.is_production is True
    assert settings.is_development is False
