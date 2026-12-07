"""The checker link the Action puts at the end of a public repository's job summary.

The link reruns this check on the repo checker page, so it carries the same Python
versions and targets the run used, as the page's own ``toQuery`` does. Nothing is
printed for a private repository (the page reads public repos only), when the
``share`` input is false, or when the run did not say which repo it was for.
"""
import os
import sys
from urllib.parse import quote

CHECK_URL = "https://wheelgap.github.io/tracker/check/"
PYTHON_FLAGS = ("-p", "--python")
TARGET_FLAGS = ("-t", "--target", "--targets")


def _values(argv):
    """The Python versions and targets named on the command line, in order."""
    pythons, targets = [], []
    index = 0
    while index < len(argv):
        arg = argv[index]
        for flags, bucket in ((PYTHON_FLAGS, pythons), (TARGET_FLAGS, targets)):
            if arg in flags:
                if index + 1 < len(argv):
                    bucket.extend(_split(argv[index + 1]))
                index += 1
                break
            matched = next((flag + "=" for flag in flags if arg.startswith(flag + "=")), None)
            if matched is not None:
                bucket.extend(_split(arg[len(matched):]))
                break
        index += 1
    return _unique(pythons), _unique(targets)


def _split(value):
    return [part.strip() for part in value.split(",") if part.strip()]


def _unique(values):
    return list(dict.fromkeys(values))


def share_url(argv, repo, environ=None):
    """The checker URL for this run, or None when there is nothing to share."""
    environ = os.environ if environ is None else environ
    if not repo or "/" not in repo:
        return None
    if environ.get("WHEELGAP_REPO_PRIVATE", "true").strip().lower() != "false":
        return None
    if environ.get("WHEELGAP_SHARE", "true").strip().lower() == "false":
        return None
    query = ["repo=" + quote(repo, safe="/")]
    pythons, targets = _values(argv)
    if pythons:
        query.append("py=" + quote(",".join(pythons), safe=","))
    if targets:
        query.append("t=" + quote(",".join(targets), safe=","))
    return CHECK_URL + "?" + "&".join(query)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    url = share_url(argv, os.environ.get("WHEELGAP_REPO", "").strip())
    if url:
        print(url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
