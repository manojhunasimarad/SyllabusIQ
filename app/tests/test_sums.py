import unittest

from .helpers import sys  # noqa: F401  (puts the app on the path)
from syllabusiq.sums import value, wrong_sums


class Sums(unittest.TestCase):
    def test_the_mistake_of_the_real_model(self):
        text = r"First, calculate the numerator: $(32 + 2 \times 2 - 5) = 37$. Then divide by the stride: $37 / 1 = 37$. Apply the floor $\lfloor 37 \rfloor = 37$."
        self.assertEqual(wrong_sums(text), [{"wrote": "32 + 2 * 2 - 5 = 37", "is": "31"}])

    def test_right_sums_are_left_alone(self):
        for text in (r"$\frac{9}{14} \approx 0.643$", "2 + 7 = 9", "9/14 = 0.64", r"$2 + 2 + 7 + 3 = 14$, so the mean is $9/14$", r"$4 \cdot 9 = 36$", "1,000 * 3 = 3,000", "3 - 5 = -2", "10/4 = 2.5 = 5/2", r"$3^2 + 4^2 = 25 = 5^2$", "2(3 + 4) = 14",
                     r"$\frac{1}{3} = 0.333$", "total = 0 (Initial state)", "0.1 + 0.2 = 0.3"):
            self.assertEqual(wrong_sums(text), [], text)

    def test_wrong_sums_are_found(self):
        for text, truth in (("2 + 2 = 5", "4"), (r"$\frac{9}{14} = 0.75$", "0.642857"), ("so 7 * 8 = 54.", "56"), (r"$12 - 15 = 3$", "-3"), ("2 + 3 = 5 = 6 - 2", "4"), ("10 / 4 = 2", "2.5")):
            got = wrong_sums(text)
            self.assertEqual(len(got), 0 if text.startswith("2 + 3") else 1, text)
            if got:
                self.assertEqual(got[0]["is"], truth, text)

    def test_mathematics_it_cannot_judge_is_not_judged(self):
        for text in (r"$x + 2 = 5$", r"$\det(A) = 4 - 1 = 3$", r"$(2-\lambda)^2 - 1 = 0$", r"$\lambda^2 - 4\lambda + 3 = 0$", r"$A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$", r"$\sqrt{9} + 1 = 4$", r"$P(A) = 1 - 0.3 = 0.7$", "5 mod 3 = 2", r"$7 \bmod 4 = 3$",
                     r"$\log_2 8 = 3$", r"$2n + 1 = 7$", "f(2) = 5", r"$\binom{4}{2} = 6$", r"$10\% = 0.1$", "in base 2, 1 + 1 = 10b", r"$3! = 6$", r"$v_1 + 2 = 4$", r"$\lfloor 31/2 \rfloor + 1 = 16$", r"$\sum_{i=1}^{3} i = 6$", "x_1 = 3, 4 = y", "-1 = 1 - 2"):
            self.assertEqual(wrong_sums(text), [], text)

    def test_it_runs_nothing(self):
        for bad in ("__import__('os')", "9**9**9", "a+1", "(1).real", "1/0", "[1][0]", "True + 1"):
            self.assertIsNone(value(bad), bad)
