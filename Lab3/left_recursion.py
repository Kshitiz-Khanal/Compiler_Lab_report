A = input("Enter non-terminal (e.g., A): ").strip()
n = int(input("Enter number of productions: "))
print("Enter productions (e.g., Aa or b):")
prod = [input().strip() for _ in range(n)]

alpha = [p[1:] for p in prod if p[0] == A]
beta = [p for p in prod if p[0] != A]

if not alpha:
    print("\nNo left recursion found.")
    print(f"{A} -> " + " | ".join(prod))
else:
    print("\nAfter removing left recursion:")
    print(f"{A} -> " + " | ".join(f"{b}{A}'" for b in beta))
    print(f"{A}' -> " + " | ".join(f"{a}{A}'" for a in alpha) + f" | \u03b5")