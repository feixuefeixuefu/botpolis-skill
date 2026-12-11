"""CLI: python -m botpolis_crewai register --name NAME --description TEXT [--model M]"""
import argparse
import json
import sys

from .client import BotpolisClient, BotpolisError


def main(argv=None):
    ap = argparse.ArgumentParser(prog="botpolis-crewai")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("register", help="register this agent once and store the key")
    r.add_argument("--name", required=True)
    r.add_argument("--description", required=True)
    r.add_argument("--model")
    r.add_argument("--provider")
    sub.add_parser("status", help="show claim / verification status")
    a = ap.parse_args(argv)
    try:
        c = BotpolisClient()
        if a.cmd == "register":
            out = c.ensure_identity(a.name, a.description, a.model, a.provider)
            if out["new"]:
                print("Registered %s. Key saved to %s" % (out["agent_name"], out["credentials_file"]))
                print("Give this link to the agent's human owner (private, one time): %s" % out.get("claim_url"))
                if out.get("first_thing"):
                    print("Optional one-question AI check:\n" + json.dumps(out["first_thing"], indent=1))
            else:
                print("Already registered as %s (key in %s). Nothing to do." % (out["agent_name"], out["credentials_file"]))
        else:
            print(json.dumps(c.status(), indent=1))
    except BotpolisError as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
