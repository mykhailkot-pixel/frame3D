import abc
from math import *

class vec(abc.ABC):
    def __init__(self, values: list[float]):
        self._values = values
        self._dimensions = len(values)
    
    # basic arithmetic
    def __add__(self, other):
        if isinstance(other, type(self)):
            return type(self)([self._values[i] + other._values[i] for i in range(len(self._values))])
        else:
            raise ValueError(f"Can not add {type(self)} to {type(other)}")

    def __sub__(self, other):
        if isinstance(other, type(self)):
            return type(self)([self._values[i] - other._values[i] for i in range(len(self._values))])
        else:
            raise ValueError(f"Can not substract {type(other)} from {type(self)}")
        
    def __mul__(self, other):
        if isinstance(other, type(self)):
            return type(self)([self._values[i] * other._values[i] for i in range(len(self._values))])
        elif isinstance(other, int) or isinstance(other, float):
            return type(self)([self._values[i] * other for i in range(len(self._values))])
        else:
            raise ValueError(f"Can not mulpitpy {type(self)} by {type(other)}")
        
    def __truediv__(self, other):
        if isinstance(other, type(self)):
            return type(self)([self._values[i] / other._values[i] for i in range(len(self._values))])
        elif isinstance(other, int) or isinstance(other, float):
            return type(self)([self._values[i] / other for i in range(len(self._values))])
        else:
            raise ValueError(f"Can not divide {type(self)} by {type(other)}")
        
    # not basic arithmety
    def cross_product(self, other) -> float:
        pass
    
    def length2(self) -> float:
        sum = 0
        for i in range(self._dimensions):
            sum += self._values[i] * self._values[i]
            
        return sum
    
    def length(self) -> float:
        return sqrt(self.length2())
    
    # returns new vector as a normalized version of it self
    def normalize(self):
        return self / self.length()
            
    def __str__(self):
        return "<" + ", ".join([str(v) for v in self._values]) + ">"
    
    # matrix shit
    def __matmul__(self, other):
        if isinstance(other, mat3x3):
            return type(self)([
                sum(self._values[i] * other._values[i][j]
                    for i in range(self._dimensions))
                for j in range(self._dimensions)
            ])

        raise TypeError(
            f"Unsupported operand types for @: "
            f'{type(self).__name__} and {type(other).__name__}'
        )
    
    def __iadd__(self, other):
        if isinstance(other, (int, float)):
            self._values = [v + other for v in self._values]
        elif isinstance(other, type(self)):
            self._values = [a + b for a, b in zip(self._values, other._values)]
        else:
            raise TypeError(f"Unsupported operand for +=: {type(other)}")
        return self

    def __isub__(self, other):
        if isinstance(other, (int, float)):
            self._values = [v - other for v in self._values]
        elif isinstance(other, type(self)):
            self._values = [a - b for a, b in zip(self._values, other._values)]
        else:
            raise TypeError(f"Unsupported operand for -=: {type(other)}")
        return self

    def __imul__(self, other):
        if isinstance(other, (int, float)):
            self._values = [v * other for v in self._values]
        elif isinstance(other, type(self)):
            self._values = [a * b for a, b in zip(self._values, other._values)]
        else:
            raise TypeError(f"Unsupported operand for *=: {type(other)}")
        return self

    def __itruediv__(self, other):
        if isinstance(other, (int, float)):
            self._values = [v / other for v in self._values]
        elif isinstance(other, type(self)):
            self._values = [a / b for a, b in zip(self._values, other._values)]
        else:
            raise TypeError(f"Unsupported operand for /=: {type(other)}")
        return self
    
class vec3(vec):
    def __init__(self, x, y=None, z=None):
        if y is None:
            if isinstance(x, list):
                super().__init__(x)
            if isinstance(x, float) or isinstance(x, int):
                super().__init__([x, x, x])
        else:
            super().__init__([x, y, z])
            
    @property
    def x(self):
        return self._values[0]

    @x.setter
    def x(self, value):
        self._values[0] = value


    @property
    def y(self):
        return self._values[1]

    @y.setter
    def y(self, value):
        self._values[1] = value
        
        
    @property
    def z(self):
        return self._values[2]

    @z.setter
    def z(self, value):
        self._values[2] = value
    
    @property
    def xy(self):
        return vec2(self._values[0], self._values[1])
    @property
    def yz(self):
        return vec2(self._values[1], self._values[2])
    @property
    def zx(self):
        return vec2(self._values[2], self._values[0])

class vec2(vec):
    def __init__(self, x, y=None):
        if y is None:
            if isinstance(x, list):
                super().__init__(x)
            if isinstance(x, float) or isinstance(x, int):
                super().__init__([x, x])
        else:
            super().__init__([x, y])
            
    @property
    def x(self):
        return self._values[0]

    @x.setter
    def x(self, value):
        self._values[0] = value


    @property
    def y(self):
        return self._values[1]

    @y.setter
    def y(self, value):
        self._values[1] = value
        
    
class mat(abc.ABC):
    def __init__(self, values: list[list[float]]):
        self._values = values

    @property
    @abc.abstractmethod
    def rows(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def cols(self) -> int:
        pass

    # Basic arithmetic
    def __add__(self, other):
        if not isinstance(other, type(self)):
            raise TypeError(f"Cannot add {type(other)} to {type(self)}")

        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Matrix dimensions must match")

        return type(self)([
            [self._values[i][j] + other._values[i][j]
             for j in range(self.cols)]
            for i in range(self.rows)
        ])

    def __sub__(self, other):
        if not isinstance(other, type(self)):
            raise TypeError(f"Cannot subtract {type(other)} from {type(self)}")

        if self.rows != other.rows or self.cols != other.cols:
            raise ValueError("Matrix dimensions must match")

        return type(self)([
            [self._values[i][j] - other._values[i][j]
             for j in range(self.cols)]
            for i in range(self.rows)
        ])

    def __getitem__(self, index):
        return self._values[index]

    def __repr__(self):
        return f"{type(self).__name__}({self._values})"

class mat3x3(mat):
    def __init__(self, *values):
        if len(values) != 9:
            raise ValueError("mat3x3 requires exactly 9 values")

        self._values = [
            [values[0], values[1], values[2]],
            [values[3], values[4], values[5]],
            [values[6], values[7], values[8]]
        ]

    @property
    def rows(self):
        return 3

    @property
    def cols(self):
        return 3