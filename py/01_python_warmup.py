
def collect_skills():
    skills = []

    count = int(input("How many skills do you know? "))

    for i in range(count):
        skill = input(f"Enter skill {i + 1}: ")
        skills.append(skill)

    return skills


def make_summary(name, skills):
    acquired_skills = ", ".join(skills)

    return f"{name} knows {len(skills)} technologies: {acquired_skills}."


def main():
    name = input("Enter your name: ")

    skills = collect_skills()

    summary = make_summary(name, skills)

    print("\n" + summary)


if __name__ == "__main__":
    main()
