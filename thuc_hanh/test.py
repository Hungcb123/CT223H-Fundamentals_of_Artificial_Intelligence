import random
import math
def printTamGiac():
    a = random.randint(1, 20)
    b = random.randint(1, 20)
    c = math.sqrt(math.pow(a, 2) + math.pow(b, 2))
    return a, b, round(c)

def main():
    for i in range(1, 10):
        a, b, c = printTamGiac()
        print("dien tich tam giac ", a, b, c, ":",i, " : ", 0.5*a*b)

if __name__ == "__main__":
    main()

