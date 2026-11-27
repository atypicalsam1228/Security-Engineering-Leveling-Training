"""ENG-0H: ENG-0 for learners on a hosted lab. Same steps; the setup is an SSH sign-in instead of building a lab.

Built from ENG-0 at import time so the four steps never drift apart. Every wording change is listed in
SWAPS and must match at least once, so a change to ENG-0 that breaks one fails loudly here.
"""
import copy
import importlib.util
from pathlib import Path


def _load_base() -> dict:
    path = Path(__file__).with_name("eng_0.py")
    spec = importlib.util.spec_from_file_location("eng_0_base", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.MODULE


def _swap(obj, old: str, new: str) -> tuple:
    """Return (copy of obj with old replaced by new in every string, number of replacements)."""
    if isinstance(obj, str):
        return obj.replace(old, new), obj.count(old)
    if isinstance(obj, dict):
        pairs = {k: _swap(v, old, new) for k, v in obj.items()}
        return {k: v for k, (v, _) in pairs.items()}, sum(n for _, n in pairs.values())
    if isinstance(obj, (list, tuple)):
        items = [_swap(v, old, new) for v in obj]
        return type(obj)(v for v, _ in items), sum(n for _, n in items)
    return obj, 0


SWAPS = [
    # The ENG-0 diagram zone label is wrapped by hand, so the swap matches its two-line form.
    ("Lab shell (a container on your\ncomputer)", "Lab shell (a container on the\naccess server)"),
    ("Lab shell, on your computer, holds every command you need, so nothing is installed and the steps are the same on Mac and Windows.",
     "Lab shell, on the access server you sign in to, holds every command you need, so you install nothing and the steps are the same for everyone."),
    ("A container on your laptop", "A container on the access server"),
    ("so your laptop needs no VPN", "so the access server needs no VPN"),
    ("Your home directory is kept on your computer, in the lab-workspace folder, so files you save there are still there the next time you open lab shell.",
     "Your home directory is kept on the access server, in your own account, so files you save there are still there the next time you open lab shell."),
    ("Your own folder inside lab shell, written ~. It is kept in the lab-workspace folder on your computer, so what you save there stays between sessions.",
     "Your own folder inside lab shell, written ~. It is kept in your own account on the access server, so what you save there stays between sessions."),
    ("not on your laptop, until you clone it", "not on the access server, until you clone it"),
    ("and lab down removes it so it stops costing money.", "and your trainer removes it at the end of the session so it stops costing money."),
    ("Lab shell runs on your computer,", "Lab shell runs on the access server,"),
    ("Type this command in the terminal where you started the lab.",
     "Type this command in the terminal where you signed in to the access server."),
]

SETUP = {
    "title": "Before you start: sign in to your hosted lab",
    "intro": "Your trainer has already built your lab. You sign in to the access server with a key file, and everything else runs there. "
             "Do this part in PowerShell on Windows or Terminal on Mac, never inside lab shell.",
    "needs": [
        "Your user name (eng-l1, eng-l2 or eng-l3), your key file and the address of the access server. Your trainer sends all three. "
        "The key file works like a password, so keep it private and never send it on.",
        "A terminal with an SSH client. Windows 10 and 11 have one built into PowerShell, and a Mac has one in Terminal.",
        "The time your session ends. Your trainer removes every lab at the end of the day, and everything in it is deleted, "
        "including Gitea and the files you made. Copy out anything you want to keep before then.",
    ],
    "blocks": [
        {
            "label": "Windows Sign-in: Protect your key file, then sign in to the access server",
            "intro": "You will now lock down your key file so only you can read it, then sign in. Windows refuses to use a key file that other accounts can read.",
            "sequence": [
                "First, save the key file your trainer sent in your Downloads folder. Replace eng-l1 below with your own user name, and SERVER-ADDRESS with the address your trainer gave you.",
                "Paste the whole block below into PowerShell.",
                "The first time you connect, SSH asks whether to trust the server. Type yes and press Enter.",
                "Finally, if you see Permission denied (publickey), check that the user name and the key file name match, and that you ran the icacls lines.",
            ],
            "lang": "powershell",
            "code": '$key = "$HOME\\Downloads\\eng-l1"\n'
                    'icacls $key /inheritance:r\n'
                    'icacls $key /grant:r "${env:USERNAME}:R"\n'
                    'ssh -i $key eng-l1@SERVER-ADDRESS',
            "expect": "Example only. icacls reports that it processed the file. ssh then shows a welcome line and a prompt that starts with your user name.",
            "lines": [
                ('$key = "$HOME\\Downloads\\eng-l1"', "Stores the path of your key file in a variable.", "The next three lines all use it, so you set it once."),
                ("icacls $key /inheritance:r", "Removes the permissions the file inherited from the folder.", "Other accounts on the computer can then no longer read your key."),
                ('icacls $key /grant:r "${env:USERNAME}:R"', "Gives only your own account permission to read the file.", "SSH refuses a key file that anyone else can read."),
                ("ssh -i $key eng-l1@SERVER-ADDRESS", "Signs you in to the access server as your user, using the key file instead of a password.", "The server holds only the public half of your key, so nothing secret crosses the network."),
            ],
        },
        {
            "label": "Mac Sign-in: Protect your key file, then sign in to the access server",
            "intro": "Mac version of the Windows block above, using Terminal and bash commands.",
            "sequence": [
                "First, save the key file your trainer sent in your Downloads folder. Replace eng-l1 below with your own user name, and SERVER-ADDRESS with the address your trainer gave you.",
                "Paste the whole block below into Terminal.",
                "The first time you connect, SSH asks whether to trust the server. Type yes and press Enter.",
            ],
            "lang": "bash",
            "code": 'chmod 600 "$HOME/Downloads/eng-l1"\n'
                    'ssh -i "$HOME/Downloads/eng-l1" eng-l1@SERVER-ADDRESS',
            "expect": "Example only. chmod prints nothing. ssh then shows a welcome line and a prompt that starts with your user name.",
            "lines": [
                ('chmod 600 "$HOME/Downloads/eng-l1"', "Lets only you read and write the key file.", "SSH refuses a key file that anyone else can read."),
                ('ssh -i ... eng-l1@SERVER-ADDRESS', "Signs you in to the access server as your user, using the key file instead of a password.", "The server holds only the public half of your key, so nothing secret crosses the network."),
            ],
        },
        {
            "label": "Lab Start: Check your account and load this module",
            "intro": "You will now check that you are signed in as yourself and load the starting state for this module. Type these on the access server, not inside lab shell.",
            "sequence": [
                "First, run whoami. It must print your own user name (eng-l1, eng-l2 or eng-l3).",
                "Next, run lab start eng-0. It loads the sandbox repository and the demo app that the steps use. It needs no AWS sign-in, because your lab is already built.",
                "Finally, you never run lab up or lab down. Your trainer removes the lab.",
            ],
            "lang": "bash",
            "code": "whoami\nlab start eng-0",
            "expect": "Example only. whoami prints your user name. lab start reports that eng-0 is loaded.",
            "lines": [
                ("whoami", "Prints the account you are signed in as.", "Each learner has their own account and their own lab, so check you are in yours."),
                ("lab start eng-0", "Loads the starting state for this module in your lab.", "It creates the sandbox repository and the demo app that the steps use."),
            ],
        },
    ],
    "checkpoint": "You are signed in to the access server as your own user, and lab start eng-0 has reported success. You never run lab up or lab down.",
}

EXTRA_TERMS = [
    ("SSH", "A way to sign in to another computer over the network and type commands on it. A key file proves who you are, so no password is sent."),
    ("Key file", "A small secret file that works like a password for SSH. Keep it private."),
    ("Access server", "The shared computer you sign in to. Lab shell and your lab commands run on it, and they reach your own cluster."),
]


def _build() -> dict:
    module = copy.deepcopy(_load_base())
    for old, new in SWAPS:
        module, count = _swap(module, old, new)
        if count == 0:
            raise ValueError(f"ENG-0H: wording to replace was not found in ENG-0: {old[:60]}")
    module.update({
        "id": "ENG-0H",
        "slug": "Hosted",
        "title": "Terminal, Git and Your Lab (hosted)",
        "hosted": True,
        "prereq": ["Your trainer has built your lab and sent you a user name, a key file and the access server address. No other module is needed."],
        "setup": SETUP,
        "tools": ["SSH", *module["tools"]],
    })
    module["lab"] = {**module["lab"], "start": "lab start eng-0"}
    module["draft"] = (
        "The hosted sign-in has not been run end to end. Assumptions to confirm on the first hosted run. "
        "(1) provision-learner.ps1 Deliver copies lab.env and the kubeconfig so lab start eng-0 works for the learner without AWS keys. "
        "(2) lab start eng-0 is safe to run as the learner and, if the trainer already ran it, is safe to run again. "
        "(3) The Windows icacls lines are enough for the built-in OpenSSH client to accept the key file. "
        "(4) The steps below are the ENG-0 steps unchanged; their own assumptions are listed in ENG-0."
    )
    module["terms"] = [t for t in module["terms"] if t[0] != "Training folder"] + EXTRA_TERMS
    module["command_list"] = [
        {"heading": "Start: on the access server, not in lab shell", "code": "lab start eng-0"},
        *[g for g in module["command_list"] if g["heading"].startswith("Step ")],
    ]
    module["glossary"] = [g for g in module["glossary"] if g[0] != "Deployment"]  # only ENG-0's setup used it
    module["command_list_intro"] = (
        "You do not need this section. The Command List lists every command from the steps above, in order and with no explanation, "
        "for repeating the module or finding a command fast. The commands for Step 1 onward run in lab shell; "
        "the first command of Step 1 opens it."
    )
    return module


MODULE = _build()
