# 定期推送配置指南

## 概述

使用系统定时任务定期运行 ai-paper-scout，自动推荐新论文。

## macOS (launchd)

创建 `~/Library/LaunchAgents/com.ai-paper-scout.plist`：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.ai-paper-scout</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/path/to/skills/ai-paper-scout/scripts/main.py</string>
        <string>--keywords</string>
        <string>auto</string>
        <string>--project</string>
        <string>your-project</string>
        <string>--weekly-digest</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Weekday</key>
        <integer>1</integer>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
</dict>
</plist>
```

加载任务：
```bash
launchctl load ~/Library/LaunchAgents/com.ai-paper-scout.plist
```

## Linux (systemd timer)

创建 `~/.config/systemd/user/ai-paper-scout.service`：

```ini
[Unit]
Description=AI Paper Scout

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /path/to/scripts/main.py --keywords auto --project your-project --weekly-digest
```

创建 `~/.config/systemd/user/ai-paper-scout.timer`：

```ini
[Unit]
Description=AI Paper Scout Timer

[Timer]
OnCalendar=Mon 09:00
Persistent=true

[Install]
WantedBy=timers.target
```

启用定时器：
```bash
systemctl --user enable ai-paper-scout.timer
systemctl --user start ai-paper-scout.timer
```

## cron (通用)

编辑 crontab：
```bash
crontab -e
```

添加：
```
0 9 * * 1 cd /path/to/skills/ai-paper-scout && python3 scripts/main.py --keywords auto --project your-project --weekly-digest
```

## 输出位置

推送消息保存到：`output/{project}/digest-{date}.md`
