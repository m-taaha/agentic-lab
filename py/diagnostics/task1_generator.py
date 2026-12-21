
def collect_numbers():
    numbers = []

    count = int(input("How many numbers do you want to enter? "))

    for i in range(count):
        number = int(input(f"Enter number {i + 1}: "))
        numbers.append(number)

    return numbers


def positive_numbers(numbers):
    for number in numbers:
        if number > 0:
            yield number


def main():
    numbers = collect_numbers()

    positive_number_generator = positive_numbers(numbers)

    print("\nPositive numbers:")

    found = False

    for number in positive_number_generator:
        print(number)
        found = True

    if not found:
        print("No positive numbers found.")


if __name__ == "__main__":
    main()
