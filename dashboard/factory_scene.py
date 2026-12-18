import numpy as np
import plotly.graph_objects as go

STATUS_COLORS = {
    "normal": "#5EAA8B",
    "warning": "#E5B85C",
    "critical": "#EF6464",
    "unknown": "#64748B",
    "stopped": "#475569",
}

METAL = "#8295A5"
DARK_METAL = "#394B59"
LIGHT_METAL = "#B1BEC8"

POSITIONS = {
    "M-101": (-4, 2),
    "M-102": (4, 2),
    "M-103": (-4, -2),
    "M-104": (4, -2),
}


class MeshBatch:
    def __init__(self):
        self.groups = {}

    def add(self, color, vertices, faces):
        group = self.groups.setdefault(
            color, {"vertices": [], "faces": []}
        )

        offset = len(group["vertices"])

        group["vertices"].extend(vertices)
        group["faces"].extend(
            tuple(index + offset for index in face)
            for face in faces
        )

    def render(self, figure):
        for color, group in self.groups.items():
            vertices = np.asarray(group["vertices"])
            faces = np.asarray(group["faces"])

            figure.add_trace(
                go.Mesh3d(
                    x=vertices[:, 0],
                    y=vertices[:, 1],
                    z=vertices[:, 2],
                    i=faces[:, 0],
                    j=faces[:, 1],
                    k=faces[:, 2],
                    color=color,
                    flatshading=True,
                    hoverinfo="skip",
                    showlegend=False,
                    lighting={
                        "ambient": 0.65,
                        "diffuse": 0.8,
                        "specular": 0.25,
                    },
                )
            )

    def add_trace(self, trace):
        self.figure.add_trace(trace)


def add_box(figure, center, size, color):
    x, y, z = center
    dx, dy, dz = (value / 2 for value in size)

    vertices = [
        (x-dx, y-dy, z-dz),
        (x+dx, y-dy, z-dz),
        (x+dx, y+dy, z-dz),
        (x-dx, y+dy, z-dz),
        (x-dx, y-dy, z+dz),
        (x+dx, y-dy, z+dz),
        (x+dx, y+dy, z+dz),
        (x-dx, y+dy, z+dz),
    ]

    faces = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6),
        (3, 0, 4), (3, 4, 7),
    ]

    figure.add(color, vertices, faces)


def add_cylinder(
    figure, center, radius, length, color, axis="z"
):
    segments = 32
    theta = np.linspace(
        0, 2 * np.pi, segments, endpoint=False
    )

    vertices = []
    x, y, z = center

    for height in (-length / 2, length / 2):
        for angle in theta:
            a = radius * np.cos(angle)
            b = radius * np.sin(angle)

            if axis == "x":
                point = (x + height, y + a, z + b)
            elif axis == "y":
                point = (x + b, y + height, z + a)
            else:
                point = (x + a, y + b, z + height)

            vertices.append(point)

    faces = []

    for i in range(segments):
        j = (i + 1) % segments

        faces.extend([
            (i, j, segments + j),
            (i, segments + j, segments + i),
        ])

    for i in range(1, segments - 1):
        faces.extend([
            (0, i + 1, i),
            (segments, segments + i, segments + i + 1),
        ])

    figure.add(color, vertices, faces)


def draw_motor(figure, x, y):
    add_box(
        figure, (x, y, 0.2),
        (3.0, 2.0, 0.4), DARK_METAL
    )

    add_cylinder(
        figure, (x, y, 1.05),
        0.7, 2.0, METAL, axis="x"
    )

    for offset in np.linspace(-0.8, 0.8, 7):
        add_cylinder(
            figure, (x + offset, y, 1.05),
            0.77, 0.07, DARK_METAL, axis="x"
        )

    add_cylinder(
        figure, (x + 1.15, y, 1.05),
        0.23, 0.6, LIGHT_METAL, axis="x"
    )

    add_box(
        figure, (x, y, 1.85),
        (0.8, 0.7, 0.35), DARK_METAL
    )


def draw_press(figure, x, y):
    add_box(
        figure, (x, y, 0.2),
        (2.8, 2.0, 0.4), DARK_METAL
    )

    for offset in (-1.05, 1.05):
        add_box(
            figure, (x + offset, y, 1.6),
            (0.3, 0.65, 2.8), METAL
        )

    add_box(
        figure, (x, y, 3.0),
        (2.8, 1.7, 0.5), DARK_METAL
    )

    add_box(
        figure, (x, y, 0.85),
        (2.0, 1.4, 0.3), LIGHT_METAL
    )

    add_cylinder(
        figure, (x, y, 2.2),
        0.38, 1.1, METAL
    )

    add_box(
        figure, (x, y, 1.55),
        (1.2, 1.0, 0.25), LIGHT_METAL
    )


def draw_conveyor(figure, x, y):
    add_box(
        figure, (x, y, 0.9),
        (4.0, 1.5, 0.3), DARK_METAL
    )

    for dx in (-1.6, 1.6):
        for dy in (-0.5, 0.5):
            add_box(
                figure, (x + dx, y + dy, 0.4),
                (0.2, 0.2, 0.8), METAL
            )

    for offset in np.linspace(-1.8, 1.8, 12):
        add_cylinder(
            figure, (x + offset, y, 1.15),
            0.13, 1.4, LIGHT_METAL, axis="y"
        )

    for offset in (-0.8, 0.8):
        add_box(
            figure, (x, y + offset, 1.1),
            (4.1, 0.12, 0.3), METAL
        )


def draw_robot(figure, x, y):
    add_box(
        figure, (x, y, 0.2),
        (2.0, 1.8, 0.4), DARK_METAL
    )

    add_cylinder(
        figure, (x, y, 0.65),
        0.6, 0.6, METAL
    )

    figure.add_trace(
        go.Scatter3d(
            x=[x, x, x + 0.8, x + 1.4],
            y=[y, y, y, y],
            z=[0.9, 2.0, 2.9, 2.1],
            mode="lines+markers",
            line={"color": "#D4A454", "width": 22},
            marker={"size": 8, "color": METAL},
            hoverinfo="skip",
            showlegend=False,
        )
    )

    add_box(
        figure, (x + 1.4, y, 1.9),
        (0.4, 0.45, 0.35), LIGHT_METAL
    )

    for offset in (-0.18, 0.18):
        add_box(
            figure, (x + 1.4, y + offset, 1.65),
            (0.12, 0.12, 0.35), DARK_METAL
        )


def build_factory_scene(machines, latest):
    figure = go.Figure()
    batch = MeshBatch()
    batch.figure = figure

    add_box(
        batch, (0, 0, -0.15),
        (16, 10, 0.3), "#344452"
    )

    for y in (-4.6, 0, 4.6):
        figure.add_trace(
            go.Scatter3d(
                x=[-7.6, 7.6],
                y=[y, y],
                z=[0.03, 0.03],
                mode="lines",
                line={
                    "color": "#D4A454",
                    "width": 4,
                    "dash": "dash",
                },
                hoverinfo="skip",
                showlegend=False,
            )
        )

    builders = {
        "M-101": draw_motor,
        "M-102": draw_press,
        "M-103": draw_conveyor,
        "M-104": draw_robot,
    }

    for machine in machines:
        machine_id = machine["machine_id"]
        x, y = POSITIONS[machine_id]

        builders[machine_id](batch, x, y)

        record = latest.get(machine_id)
        status = "unknown"
        details = "No sensor readings available"

        if record:
            result = record["result"]
            reading = result["reading"]
            status = result["monitoring"]["status"]
            risk = result["prediction"]["risk_score"]

            details = (
                f"Status: {status.title()}<br>"
                f"Risk score: {risk}/100<br>"
                f"Temperature: {reading['temperature']} °C<br>"
                f"Vibration: {reading['vibration']}<br>"
                f"Load: {reading['load']}%"
            )

        figure.add_trace(
            go.Scatter3d(
                x=[x],
                y=[y],
                z=[3.7],
                mode="markers+text",
                marker={
                    "size": 9,
                    "color": STATUS_COLORS[status],
                },
                text=[machine_id],
                textposition="top center",
                textfont={"size": 11, "color": "#E5EAF0"},
                hovertext=[f"{machine_id} — {machine['name']}<br>{details}"],
                hoverinfo="text",
                showlegend=False,
            )
        )

    batch.render(figure)

    axis = {
        "visible": False,
        "showbackground": False,
        "showgrid": False,
    }

    figure.update_layout(
        height=540,
        paper_bgcolor="rgba(0,0,0,0)",
        margin={"l": 0, "r": 0, "t": 10, "b": 0},
        scene={
            "xaxis": {**axis, "range": [-8.5, 8.5]},
            "yaxis": {**axis, "range": [-5.5, 5.5]},
            "zaxis": {**axis, "range": [-0.5, 4.5]},
            "aspectmode": "manual",
            "aspectratio": {"x": 1.7, "y": 1.1, "z": 0.65},
            "camera": {
                "eye": {"x": 0.65, "y": -1.55, "z": 1.15}
            },
            "bgcolor": "rgba(0,0,0,0)",
        },
        uirevision="factory-layout",
    )

    return figure
