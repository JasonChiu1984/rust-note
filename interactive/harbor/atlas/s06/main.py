blocked, paid, admin = False, False, True
allowed = not blocked and (paid or admin)
print("allow" if allowed else "deny")
