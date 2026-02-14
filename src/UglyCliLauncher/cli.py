import argparse
from UglyCliLauncher.core.installer import sync
from UglyCliLauncher.storage import configure_logger


def main() :
    # ===== 配置解析器 =====
    parser = argparse.ArgumentParser(description = 'UCL')
    # 全局参数
    parser.add_argument('--more', action = 'store_true', help = 'show logs')

    # 配置主命令解析器
    sub_parsers = parser.add_subparsers(dest = 'command', help = 'some commands')

    # ===== 下载管理器 =====
    parser_version = sub_parsers.add_parser(
        'download', help = 'download manager', description = 'download manager'
    )
    version_subparsers  =  parser_version.add_subparsers(
        dest = 'download_command', help = 'download manager commands'
    )

    parser_version_sync = version_subparsers.add_parser(
        'sync', help = 'sync version list'
    )
    parser_version_sync.set_defaults(func = sync)


    # 解析
    args = parser.parse_args()

    # 配置日志系统：--more 标志启用控制台输出
    configure_logger(console_output = args.more)

    # 处理
    if hasattr(args, 'func'):
        args.func(args)
    else:
        print('help me')


if __name__ == '__main__':
    main()
