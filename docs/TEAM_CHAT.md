# Team chat (https://hq.azanguru.com/chat.html)

Founder ↔ Chief of Staff and 15 desks, like a WhatsApp group.

| Part | File | Where it runs |
|---|---|---|
| Page | tools/site_assets/chat.{html,css,js}, people.js (drawn people) | browser |
| API (feed + drop message) | server/inbox/chat.php | `aghq` PHP pool, no network, no WordPress |
| Chief (logic) | server/chat/chat_worker.py | systemd `ag-hq-chat` |
| AI call | server/chat/chat_llm.php | `agprod` via wp-cli; key stays in WordPress; model gpt-6-luna |

Layout (21 Dec 2026): WhatsApp style. Left = chat list ("HQ Team" group first and selected, then each person), right = the open chat. On a phone
the list and the chat are two screens. Group: `@Name` tags one or more people (`@Sab` = everyone), each answers for itself. Private chat: `dm` on the
message; only that person answers. Questions, work cards and results show in the group too (`in_room()` in chat_worker.py = `inRoom()` in chat.js).
Work only Claude on the Mac can do is a task titled `MAC: ...`; a Mac session should look for these first.

Flow: message → chat/in → worker. Buttons, haan/nahi, question queue, status, undo = code. Free text = AI, which can only answer,
read files, create tasks, or propose a yes/no that needs one tap. Work/answers → inbox/*.json → after 40 s quiet (Undo window)
data_push.sh → ag-hq-data push → GitHub trigger starts "Founder requests" in the cloud → result commits → sync.sh → shown in chat.
AI down or 200 calls/day reached: the message becomes a task for the Chief; buttons and "status" still work.

Office hours: office day 09:15, shifts 11:15 / 14:15 / 17:15 / 19:15 (`.claude/commands/hq-shift.md`), backup request runs 13:15, 21:15.
Second Claude account: checks at 10:15, 12:15, 15:15, 18:15, 20:15 and does only missed work (docs/cloud_jobs/backup.md).

- Off: `sudo rm /etc/ag-hq/chat.enabled; sudo systemctl stop ag-hq-chat`. Shifts off: pause them at claude.ai/code/routines.
- Logs: `journalctl -u ag-hq-chat`. Data: /var/lib/ag-hq/chat (feed.jsonl, state.json).
- Worker update: copy chat_worker.py to /usr/local/lib/ag-hq/, `systemctl restart ag-hq-chat`. Page update: tools/publish_hq.sh.
