from math import *
from time import sleep
import sys
from linear import *
import shutil

class Screen:
    def __init__(self):
        size = shutil.get_terminal_size()
        
        self.w, self.h = size.columns, size.lines
        
        self.grid = [[' ' 
            for _ in range(self.w)]
            for _ in range(self.h)]
        self.colors = [[None for _ in range(self.w)]
                       for _ in range(self.h)]
        
        self._symbolH = 22
        self._symbolW = 12
        
        self.symbolRatio = self._symbolH / self._symbolW

        self.cx = (self.w - 1) / 2
        self.cy = (self.h - 1) / 2

    def render(self) -> None:
        screen = []
        current_color = None

        for y, row in enumerate(self.grid):
            for x, symbol in enumerate(row):
                color = self.colors[y][x]
                if color != current_color:
                    if color is None:
                        screen.append("\033[0m")
                    else:
                        screen.append(f"\033[38;2;{color[0]};{color[1]};{color[2]}m")
                    current_color = color
                screen.append(symbol)
            if y < self.h - 1:
                screen.append("\n")

        if current_color is not None:
            screen.append("\033[0m")
        
        sys.stdout.write("\033[H")
        sys.stdout.write("".join(screen))
        sys.stdout.flush()
        
    def clear(self) -> None:
        self.grid = [[' ' 
            for _ in range(self.w)]
            for _ in range(self.h)]
        self.colors = [[None for _ in range(self.w)]
                       for _ in range(self.h)]
        
    def _to_screen(self, p: vec2):
        scale = min((self.w - 1) / 2, (self.h - 1) / 2 * self.symbolRatio)
        sx = self.cx + p.x * scale
        sy = self.cy - p.y * scale / self.symbolRatio

        return vec2(round(sx), round(sy))

    def bresenham(self, p1: vec2, p2: vec2, symb: str="#", color=None, end_color=None):
        pp1 = self._to_screen(p1)
        pp2 = self._to_screen(p2)
        
        x1, y1 = pp1.x, pp1.y
        x2, y2 = pp2.x, pp2.y

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        steps = max(dx, dy)
        step = 0

        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1

        err = dx - dy
        x, y = x1, y1

        while True:
            if 0 <= x < self.w and 0 <= y < self.h:
                self.grid[y][x] = symb
                if color is not None and end_color is not None:
                    t = step / steps if steps else 0
                    self.colors[y][x] = tuple(
                        round(start + (end - start) * t)
                        for start, end in zip(color, end_color)
                    )
                else:
                    self.colors[y][x] = color

            if x == x2 and y == y2:
                break

            step += 1
            e2 = 2 * err

            if e2 > -dy:
                err -= dy
                x += sx

            if e2 < dx:
                err += dx
                y += sy
                        
    def update_size(self):
        size = shutil.get_terminal_size()

        if self.w != size.columns or self.h != size.lines:
            self.w = size.columns
            self.h = size.lines

            self.grid = [[' ' for _ in range(self.w)]
                        for _ in range(self.h)]
            self.colors = [[None for _ in range(self.w)]
                           for _ in range(self.h)]

            self.cx = (self.w - 1) / 2
            self.cy = (self.h - 1) / 2


class FrameObject3D:
    def __init__(self):
        self.verticies = []
        self.edges = []

        self.position = vec3(0)
        self.rotation = vec3(0)
        self.scale = vec3(1)

    def transform_verticies(self) -> list[vec3]:
        output = []
        rotMat = self.get_rotation_matrix()

        for vert in self.verticies:
            transformed = (vert * self.scale) @ rotMat
            transformed += self.position
            output.append(transformed)

        return output
    
    def get_rotation_matrix(self) -> mat3x3:
        cx, sx = cos(self.rotation.x), sin(self.rotation.x)
        cy, sy = cos(self.rotation.y), sin(self.rotation.y)
        cz, sz = cos(self.rotation.z), sin(self.rotation.z)
        return mat3x3(
            cz*cy,  cz*sy*sx-sz*cx, cz*sy*cx+sz*sx,
            sz*cy,  sz*sy*sx+cz*cx, sz*sy*cx-cz*sx,
            -sy,    cy*sx,          cy*cx
        )
        
    def project(self, scr: Screen, cam: vec3):
        transformedVerts = self.transform_verticies()
        projectedVerticies = [self._project_point(vert + cam) for vert in transformedVerts]

        def shade(depth):
            progress = max(0, min(1, (depth - 1) / (4.5 - 1)))
            return round(255 + (64 - 255) * progress)
        
        for edge in self.edges:
            v1 = projectedVerticies[edge[0]]
            v2 = projectedVerticies[edge[1]]
            depth1 = (transformedVerts[edge[0]] + cam).length()
            depth2 = (transformedVerts[edge[1]] + cam).length()
            shade1 = shade(depth1)
            shade2 = shade(depth2)
            scr.bresenham(v1, v2, color=(shade1,) * 3, end_color=(shade2,) * 3)
            
        for v in projectedVerticies:
            p = scr._to_screen(v)
            scr.colors[p.y][p.x] = (255, 105, 180)
    
    @staticmethod
    def _project_point(p: vec3, focalLength=1.0):
        if abs(p.z) < 1e-6:
            return vec2(0, 0)

        return p.xy * (focalLength / p.z)
        
class Cube(FrameObject3D):
    def __init__(self):
        super().__init__()
        self.verticies = [
            (vec3(x, y, z) - vec3(0.5)) * 2
            for x in range(0, 2)
            for y in range(0, 2)
            for z in range(0, 2)
        ]
        
        self.edges = [(i, i ^ (1 << k)) for i in range(8) for k in range(3) if i < (i ^ (1 << k))]

class Dodecahedron(FrameObject3D):
    def __init__(self):
        super().__init__()

        phi = (1 + sqrt(5)) / 2

        self.verticies = [
            vec3(x, y, z)
            for x in (-1, 1)
            for y in (-1, 1)
            for z in (-1, 1)
        ]

        self.verticies += [
            vec3(0, y / phi, z * phi)
            for y in (-1, 1)
            for z in (-1, 1)
        ]

        self.verticies += [
            vec3(x / phi, y * phi, 0)
            for x in (-1, 1)
            for y in (-1, 1)
        ]

        self.verticies += [
            vec3(x * phi, 0, z / phi)
            for x in (-1, 1)
            for z in (-1, 1)
        ]

        self.edges = []

        edge_length = 2 / phi

        for i in range(len(self.verticies)):
            for j in range(i + 1, len(self.verticies)):
                delta = self.verticies[i] - self.verticies[j]

                if abs(delta.length2() - edge_length**2) < 1e-6:
                    self.edges.append((i, j))

c = Dodecahedron()
scr = Screen()


while True:
    scr.update_size()
    scr.clear()

    c.rotation.y+=0.01
    c.rotation.x+=0.011
    c.rotation.z+=0.005
    c.project(scr, vec3(0, 0.5, -3))

    scr.render()
    sleep(0.005)