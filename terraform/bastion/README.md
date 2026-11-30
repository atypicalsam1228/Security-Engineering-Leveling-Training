# Access bastion for hosted labs

Used only when learners do not run the lab on their own laptops. The lab owner builds one lab per learner and gives each learner an SSH sign-in to a shared access server (the bastion). Learners need no AWS account and never run `lab up` or `lab down`.

## SSH keys: the lab owner provides them
Nothing in this repository supplies learner keys. For each learner (at most three: `eng-l1`, `eng-l2`, `eng-l3`) the lab owner:

1. Creates a key pair on the owner's own computer, for example `ssh-keygen -t ed25519 -f $HOME/lab-workspace/learner-keys/eng-l1` (`provision-learner.ps1` looks for the private key at that path).
2. Puts only the public half (the `.pub` line) into `terraform.tfvars.json` under `learners`. Copy `terraform.tfvars.json.example` and replace the placeholders.
3. Sends the learner the private key through a private channel. Never commit a private key, and never reuse a key that is also used for another server or account.

`terraform.tfvars.json` is yours to fill in locally. Do not commit your real keys: add it to `.gitignore` in your own copy.

## Process
1. Fill in `terraform.tfvars.json` (`region`, `destroy_after` as YYYY-MM-DD, `learners`).
2. `terraform init` and `terraform apply` in this folder builds the bastion. Optional `ssh_cidrs` limits who can reach it; the default is key-only sign-in from anywhere.
3. Build each learner's lab with `provision-learner.ps1 -LabId eng-l1 -Action Build`. This takes about an hour and bills until it is torn down.
4. Hand it over with `-Action Deliver -BastionHost <bastion public ip>`. The learner then signs in with `ssh -i <their key> eng-l1@<bastion address>` and follows ENG-0H.
5. At the end of the day, run `-Action Down` for each learner, then `terraform destroy` here when the bastion is no longer needed.

Status: the `Deliver` action was written before the bastion existed and has not been tested.
