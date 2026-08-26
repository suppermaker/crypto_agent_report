# crypto-domain/cli.py
from importlib.metadata import entry_points

import click
from crypto_agent_core.runtime.registry.registry import DOMAIN_AGENT_ENTRY_POINT_GROUP


@click.group()
@click.version_option()
def cli():
    """密码学智能体框架命令行工具"""
    pass


@cli.command()
def list_agents():
    """列出所有可用的智能体"""
    click.echo("可用智能体:")
    try:
        eps = entry_points(group=DOMAIN_AGENT_ENTRY_POINT_GROUP)
        for ep in eps:
            click.echo(f"  - {ep.name}: {ep.value}")
    except Exception as e:
        click.echo(f"无法加载智能体列表: {e}")


@cli.command()
@click.argument("agent_name")
def run_agent(agent_name):
    """运行指定的智能体"""
    try:
        eps = entry_points(group=DOMAIN_AGENT_ENTRY_POINT_GROUP)
        for ep in eps:
            if ep.name == agent_name:
                agent_class = ep.load()
                agent = agent_class()
                agent.run()
                return

        click.echo(f"未找到智能体: {agent_name}")
        click.echo("可用智能体:")
        for ep in eps:
            click.echo(f"  - {ep.name}")
    except Exception as e:
        click.echo(f"运行智能体时出错: {e}")


@cli.command()
@click.option("--host", default="0.0.0.0", help="服务器地址")
@click.option("--port", default=8000, help="服务器端口")
def webui(host, port):
    """启动Web界面"""
    try:
        import uvicorn

        from crypto_agent_backend.src.server import app

        uvicorn.run(app, host=host, port=port)
    except ImportError:
        click.echo("WebUI后端未安装")
    except Exception as e:
        click.echo(f"启动WebUI时出错: {e}")


if __name__ == "__main__":
    cli()
