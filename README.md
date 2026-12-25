# Alert routing with n8n

n8n is a tool for connecting programs by drawing a workflow, with little code. This workflow receives alerts from other systems and decides who should hear about them.

![The workflow in the n8n editor](docs/workflow.png)

- `critical` goes to the person on call
- `warning` goes to a mailbox
- `info` is ignored
- the same alert again within 10 minutes is ignored too, so nobody gets 50 messages about one full disk
- an alert with missing or unknown fields is refused with code 400

"Fallback" in the picture is the path for everything that isn't sent on.

The person on call and the mailbox are played by a small Python program in `receiver/`, which prints what it gets.

## Run it

You need Docker with about 2 GB of free disk space.

```
docker compose up
```

The first start takes a minute. Then, in a second terminal:

```
python3 send.py critical server-1 "disk is full"
python3 send.py critical server-1 "disk is full"
python3 send.py warning server-2 "certificate expires in 10 days"
```

The answers are `sent to on-call`, `ignored, already sent` and `sent to mailbox`.

To see and change the workflow, open http://localhost:5678. n8n asks you to create an account first. It is stored only in the container.

## Good to know

The workflow remembers an alert only after it was delivered. If the receiver is down, n8n tries three times, then the sender gets code 500, and the next attempt isn't mistaken for a repeat.

## Files

- `workflow/alerts.json`: the workflow. It is loaded at every start, so changes made in the editor are gone after `docker compose down` unless you download the workflow and replace this file.
- `docker-compose.yml`: starts n8n and the receiver
- `tests/`: send real alerts to the running containers. `pip install pytest`, start the containers, then `pytest`.

## Limits

Anyone who can reach the address can send alerts, so it is only open on your own computer. A real setup would need a password on the webhook, and Teams, Slack or email in place of the receiver.
