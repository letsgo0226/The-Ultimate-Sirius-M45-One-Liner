import unittest
from fractions import Fraction
from photon_reference import compare, factored

class ReferenceTest(unittest.TestCase):
    def test_coherent_mode_mix(self):
        self.assertEqual(factored(5,2,0),((5,0),(2,0)))
        self.assertEqual(factored(5,2,2),((2,0),(5,0)))
        self.assertEqual(factored(1,0,1),((Fraction(1,2),Fraction(1,2)),
                                        (Fraction(1,2),-Fraction(1,2))))
    def test_exact_reference_and_conservation(self):
        self.assertEqual(compare((i,j) for i in range(-8,9) for j in range(-8,9)),1156)
