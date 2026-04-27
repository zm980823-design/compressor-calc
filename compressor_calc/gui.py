"""Tkinter GUI for compressor theoretical calculations."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from compressor_calc.fluids import get_state_properties
from compressor_calc.geometry import rolling_piston_displacement
from compressor_calc.performance import cooling_capacity, theoretical_mass_flow
from compressor_calc.units import (
    c_to_k,
    cm3_to_m3,
    jkg_to_kjkg,
    k_to_c,
    kjkg_to_jkg,
    m3_to_cm3,
    mm_to_m,
    mpa_to_pa,
    pa_to_mpa,
    w_to_kw,
)


WINDOW_TITLE = "\u538b\u7f29\u673a\u6d41\u4f53\u4eff\u771f\u7406\u8bba\u8ba1\u7b97\u5de5\u5177"
TAB_PROPERTIES = "\u5de5\u8d28\u7269\u6027\u67e5\u8be2"
TAB_DISPLACEMENT = "\u6c14\u7f38\u6392\u91cf\u8ba1\u7b97"
TAB_MASS_FLOW = "\u7406\u8bba\u8d28\u91cf\u6d41\u91cf\u8ba1\u7b97"
TAB_COOLING = "\u5236\u51b7\u91cf\u8ba1\u7b97"
GROUP_INPUT = "\u8f93\u5165\u53c2\u6570"
GROUP_OUTPUT = "\u8f93\u51fa\u7ed3\u679c"
ERROR_TITLE = "\u8f93\u5165\u6216\u8ba1\u7b97\u9519\u8bef"
WARNING_TITLE = "\u7ed3\u679c\u63d0\u793a"


def run_app() -> None:
    """Create and run the GUI application."""
    app = CompressorCalcApp()
    app.mainloop()


class CompressorCalcApp(tk.Tk):
    """Main application window."""

    def __init__(self) -> None:
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry("760x620")
        self.minsize(700, 560)

        container = ttk.Frame(self, padding=12)
        container.grid(sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        notebook = ttk.Notebook(container)
        notebook.grid(row=0, column=0, sticky="nsew")

        self._build_properties_tab(notebook)
        self._build_displacement_tab(notebook)
        self._build_mass_flow_tab(notebook)
        self._build_cooling_tab(notebook)

    def _build_properties_tab(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text=TAB_PROPERTIES)
        tab.columnconfigure(0, weight=1)

        inputs = ttk.LabelFrame(tab, text=GROUP_INPUT, padding=12)
        inputs.grid(row=0, column=0, sticky="ew")
        inputs.columnconfigure(1, weight=1)

        self.fluid_var = tk.StringVar(value="R32")
        self.property_pressure_var = tk.StringVar(value="1.0")
        self.property_temperature_var = tk.StringVar(value="20.0")

        ttk.Label(inputs, text="\u5de5\u8d28").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        fluid_box = ttk.Combobox(
            inputs,
            textvariable=self.fluid_var,
            values=["R32", "R410A", "R290", "\u6c34\u84b8\u6c14"],
            state="readonly",
        )
        fluid_box.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(inputs, text="\u538b\u529b MPa").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(inputs, textvariable=self.property_pressure_var).grid(
            row=1, column=1, sticky="ew", pady=4
        )

        ttk.Label(inputs, text="\u6e29\u5ea6 \u2103").grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(inputs, textvariable=self.property_temperature_var).grid(
            row=2, column=1, sticky="ew", pady=4
        )

        ttk.Button(
            inputs, text="\u8ba1\u7b97\u7269\u6027", command=self._calculate_properties
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        outputs = ttk.LabelFrame(tab, text=GROUP_OUTPUT, padding=12)
        outputs.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        outputs.columnconfigure(1, weight=1)
        tab.rowconfigure(1, weight=1)

        self.property_outputs = {
            "pressure": self._create_readonly_field(outputs, 0, "\u538b\u529b MPa"),
            "temperature": self._create_readonly_field(outputs, 1, "\u6e29\u5ea6 \u2103"),
            "density": self._create_readonly_field(outputs, 2, "\u5bc6\u5ea6 kg/m3"),
            "enthalpy": self._create_readonly_field(outputs, 3, "\u7113 kJ/kg"),
            "entropy": self._create_readonly_field(outputs, 4, "\u71b5 kJ/(kg\u00b7K)"),
            "cp": self._create_readonly_field(
                outputs, 5, "\u5b9a\u538b\u6bd4\u70ed kJ/(kg\u00b7K)"
            ),
            "cv": self._create_readonly_field(
                outputs, 6, "\u5b9a\u5bb9\u6bd4\u70ed kJ/(kg\u00b7K)"
            ),
            "viscosity": self._create_readonly_field(
                outputs, 7, "\u52a8\u529b\u9ecf\u5ea6 Pa\u00b7s"
            ),
            "conductivity": self._create_readonly_field(
                outputs, 8, "\u5bfc\u70ed\u7cfb\u6570 W/(m\u00b7K)"
            ),
            "phase": self._create_readonly_field(outputs, 9, "\u76f8\u6001"),
        }

    def _build_displacement_tab(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text=TAB_DISPLACEMENT)
        tab.columnconfigure(0, weight=1)

        inputs = ttk.LabelFrame(tab, text=GROUP_INPUT, padding=12)
        inputs.grid(row=0, column=0, sticky="ew")
        inputs.columnconfigure(1, weight=1)

        self.cylinder_diameter_var = tk.StringVar(value="40")
        self.roller_diameter_var = tk.StringVar(value="32")
        self.eccentricity_var = tk.StringVar(value="4")
        self.cylinder_height_var = tk.StringVar(value="25")
        self.cylinders_var = tk.StringVar(value="1")

        field_specs = [
            ("\u6c14\u7f38\u5185\u5f84 mm", self.cylinder_diameter_var),
            ("\u6eda\u5b50\u5916\u5f84 mm", self.roller_diameter_var),
            ("\u504f\u5fc3\u91cf mm", self.eccentricity_var),
            ("\u6c14\u7f38\u9ad8\u5ea6 mm", self.cylinder_height_var),
            ("\u6c14\u7f38\u6570", self.cylinders_var),
        ]
        for row, (label, variable) in enumerate(field_specs):
            ttk.Label(inputs, text=label).grid(
                row=row, column=0, sticky="w", padx=(0, 8), pady=4
            )
            ttk.Entry(inputs, textvariable=variable).grid(
                row=row, column=1, sticky="ew", pady=4
            )

        ttk.Button(
            inputs, text="\u8ba1\u7b97\u6392\u91cf", command=self._calculate_displacement
        ).grid(row=len(field_specs), column=0, columnspan=2, sticky="ew", pady=(10, 0))

        outputs = ttk.LabelFrame(tab, text=GROUP_OUTPUT, padding=12)
        outputs.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        outputs.columnconfigure(1, weight=1)

        self.displacement_outputs = {
            "cm3": self._create_readonly_field(
                outputs, 0, "\u7406\u8bba\u6392\u91cf cm3/rev"
            ),
            "m3": self._create_readonly_field(
                outputs, 1, "\u7406\u8bba\u6392\u91cf m3/rev"
            ),
        }

    def _build_mass_flow_tab(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text=TAB_MASS_FLOW)
        tab.columnconfigure(0, weight=1)

        inputs = ttk.LabelFrame(tab, text=GROUP_INPUT, padding=12)
        inputs.grid(row=0, column=0, sticky="ew")
        inputs.columnconfigure(1, weight=1)

        self.mass_flow_displacement_var = tk.StringVar()
        self.mass_flow_speed_var = tk.StringVar(value="3600")
        self.mass_flow_density_var = tk.StringVar()
        self.mass_flow_efficiency_var = tk.StringVar(value="1.0")

        field_specs = [
            ("\u7406\u8bba\u6392\u91cf cm3/rev", self.mass_flow_displacement_var),
            ("\u8f6c\u901f rpm", self.mass_flow_speed_var),
            ("\u5438\u6c14\u5bc6\u5ea6 kg/m3", self.mass_flow_density_var),
            ("\u5bb9\u79ef\u6548\u7387", self.mass_flow_efficiency_var),
        ]
        for row, (label, variable) in enumerate(field_specs):
            ttk.Label(inputs, text=label).grid(
                row=row, column=0, sticky="w", padx=(0, 8), pady=4
            )
            ttk.Entry(inputs, textvariable=variable).grid(
                row=row, column=1, sticky="ew", pady=4
            )

        ttk.Button(
            inputs, text="\u8ba1\u7b97\u8d28\u91cf\u6d41\u91cf", command=self._calculate_mass_flow
        ).grid(row=len(field_specs), column=0, columnspan=2, sticky="ew", pady=(10, 0))

        outputs = ttk.LabelFrame(tab, text=GROUP_OUTPUT, padding=12)
        outputs.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        outputs.columnconfigure(1, weight=1)

        self.mass_flow_outputs = {
            "kg_s": self._create_readonly_field(
                outputs, 0, "\u7406\u8bba\u8d28\u91cf\u6d41\u91cf kg/s"
            ),
            "kg_h": self._create_readonly_field(
                outputs, 1, "\u7406\u8bba\u8d28\u91cf\u6d41\u91cf kg/h"
            ),
        }

    def _build_cooling_tab(self, notebook: ttk.Notebook) -> None:
        tab = ttk.Frame(notebook, padding=12)
        notebook.add(tab, text=TAB_COOLING)
        tab.columnconfigure(0, weight=1)

        inputs = ttk.LabelFrame(tab, text=GROUP_INPUT, padding=12)
        inputs.grid(row=0, column=0, sticky="ew")
        inputs.columnconfigure(1, weight=1)

        self.cooling_mass_flow_var = tk.StringVar()
        self.cooling_h_out_var = tk.StringVar(value="410")
        self.cooling_h_in_var = tk.StringVar(value="250")

        field_specs = [
            ("\u8d28\u91cf\u6d41\u91cf kg/s", self.cooling_mass_flow_var),
            (
                "\u84b8\u53d1\u5668\u51fa\u53e3\u7113 kJ/kg",
                self.cooling_h_out_var,
            ),
            (
                "\u84b8\u53d1\u5668\u5165\u53e3\u7113 kJ/kg",
                self.cooling_h_in_var,
            ),
        ]
        for row, (label, variable) in enumerate(field_specs):
            ttk.Label(inputs, text=label).grid(
                row=row, column=0, sticky="w", padx=(0, 8), pady=4
            )
            ttk.Entry(inputs, textvariable=variable).grid(
                row=row, column=1, sticky="ew", pady=4
            )

        ttk.Button(
            inputs, text="\u8ba1\u7b97\u5236\u51b7\u91cf", command=self._calculate_cooling
        ).grid(row=len(field_specs), column=0, columnspan=2, sticky="ew", pady=(10, 0))

        outputs = ttk.LabelFrame(tab, text=GROUP_OUTPUT, padding=12)
        outputs.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        outputs.columnconfigure(1, weight=1)

        self.cooling_outputs = {
            "w": self._create_readonly_field(outputs, 0, "\u5236\u51b7\u91cf W"),
            "kw": self._create_readonly_field(outputs, 1, "\u5236\u51b7\u91cf kW"),
        }

    def _create_readonly_field(
        self, parent: ttk.Widget, row: int, label: str
    ) -> tk.StringVar:
        ttk.Label(parent, text=label).grid(
            row=row, column=0, sticky="w", padx=(0, 8), pady=4
        )
        variable = tk.StringVar()
        ttk.Entry(parent, textvariable=variable, state="readonly").grid(
            row=row, column=1, sticky="ew", pady=4
        )
        return variable

    def _read_float(self, value: str, field_name: str) -> float:
        text = value.strip()
        if not text:
            raise ValueError(f"{field_name}\u4e0d\u80fd\u4e3a\u7a7a\u3002")
        try:
            return float(text)
        except ValueError as exc:
            raise ValueError(f"{field_name}\u5fc5\u987b\u4e3a\u6570\u5b57\u3002") from exc

    def _read_int(self, value: str, field_name: str) -> int:
        text = value.strip()
        if not text:
            raise ValueError(f"{field_name}\u4e0d\u80fd\u4e3a\u7a7a\u3002")
        try:
            return int(text)
        except ValueError as exc:
            raise ValueError(f"{field_name}\u5fc5\u987b\u4e3a\u6574\u6570\u3002") from exc

    def _show_error(self, message: str) -> None:
        messagebox.showerror(ERROR_TITLE, message, parent=self)

    def _calculate_properties(self) -> None:
        try:
            fluid = self.fluid_var.get().strip()
            pressure_mpa = self._read_float(
                self.property_pressure_var.get(), "\u538b\u529b"
            )
            temperature_c = self._read_float(
                self.property_temperature_var.get(), "\u6e29\u5ea6"
            )
            props = get_state_properties(
                fluid, mpa_to_pa(pressure_mpa), c_to_k(temperature_c)
            )
            if "error" in props:
                raise ValueError(props["error"])

            self.property_outputs["pressure"].set(
                f"{pa_to_mpa(props['pressure_pa']):.3f}"
            )
            self.property_outputs["temperature"].set(
                f"{k_to_c(props['temperature_k']):.3f}"
            )
            self.property_outputs["density"].set(f"{props['density_kg_m3']:.3f}")
            self.property_outputs["enthalpy"].set(
                f"{jkg_to_kjkg(props['enthalpy_j_kg']):.3f}"
            )
            self.property_outputs["entropy"].set(
                f"{jkg_to_kjkg(props['entropy_j_kg_k']):.3f}"
            )
            self.property_outputs["cp"].set(
                f"{jkg_to_kjkg(props['cp_j_kg_k']):.3f}"
            )
            self.property_outputs["cv"].set(
                f"{jkg_to_kjkg(props['cv_j_kg_k']):.3f}"
            )
            self.property_outputs["viscosity"].set(f"{props['viscosity_pa_s']:.6g}")
            self.property_outputs["conductivity"].set(
                f"{props['conductivity_w_m_k']:.6g}"
            )
            self.property_outputs["phase"].set(str(props["phase"]))
        except Exception as exc:
            self._show_error(str(exc))

    def _calculate_displacement(self) -> None:
        try:
            displacement = rolling_piston_displacement(
                cylinder_diameter_m=mm_to_m(
                    self._read_float(
                        self.cylinder_diameter_var.get(), "\u6c14\u7f38\u5185\u5f84"
                    )
                ),
                roller_diameter_m=mm_to_m(
                    self._read_float(
                        self.roller_diameter_var.get(), "\u6eda\u5b50\u5916\u5f84"
                    )
                ),
                eccentricity_m=mm_to_m(
                    self._read_float(self.eccentricity_var.get(), "\u504f\u5fc3\u91cf")
                ),
                cylinder_height_m=mm_to_m(
                    self._read_float(
                        self.cylinder_height_var.get(), "\u6c14\u7f38\u9ad8\u5ea6"
                    )
                ),
                cylinders=self._read_int(self.cylinders_var.get(), "\u6c14\u7f38\u6570"),
            )
            self.displacement_outputs["cm3"].set(f"{m3_to_cm3(displacement):.4f}")
            self.displacement_outputs["m3"].set(f"{displacement:.4e}")
            self.mass_flow_displacement_var.set(f"{m3_to_cm3(displacement):.4f}")
        except Exception as exc:
            self._show_error(str(exc))

    def _calculate_mass_flow(self) -> None:
        try:
            volumetric_efficiency = self._read_float(
                self.mass_flow_efficiency_var.get(), "\u5bb9\u79ef\u6548\u7387"
            )
            if not 0 < volumetric_efficiency <= 1.2:
                raise ValueError(
                    "\u5bb9\u79ef\u6548\u7387\u5efa\u8bae\u8f93\u5165\u5728 0 \u5230 1.2 \u4e4b\u95f4\u3002"
                )

            mass_flow = theoretical_mass_flow(
                displacement_m3_rev=cm3_to_m3(
                    self._read_float(
                        self.mass_flow_displacement_var.get(), "\u7406\u8bba\u6392\u91cf"
                    )
                ),
                speed_rpm=self._read_float(
                    self.mass_flow_speed_var.get(), "\u8f6c\u901f"
                ),
                suction_density_kg_m3=self._read_float(
                    self.mass_flow_density_var.get(), "\u5438\u6c14\u5bc6\u5ea6"
                ),
                volumetric_efficiency=volumetric_efficiency,
            )
            self.mass_flow_outputs["kg_s"].set(f"{mass_flow:.6f}")
            self.mass_flow_outputs["kg_h"].set(f"{mass_flow * 3600.0:.6f}")
            self.cooling_mass_flow_var.set(f"{mass_flow:.6f}")
        except Exception as exc:
            self._show_error(str(exc))

    def _calculate_cooling(self) -> None:
        try:
            mass_flow = self._read_float(
                self.cooling_mass_flow_var.get(), "\u8d28\u91cf\u6d41\u91cf"
            )
            h_out = self._read_float(
                self.cooling_h_out_var.get(), "\u84b8\u53d1\u5668\u51fa\u53e3\u7113"
            )
            h_in = self._read_float(
                self.cooling_h_in_var.get(), "\u84b8\u53d1\u5668\u5165\u53e3\u7113"
            )
            capacity = cooling_capacity(
                mass_flow_kg_s=mass_flow,
                evaporator_outlet_enthalpy_j_kg=kjkg_to_jkg(h_out),
                evaporator_inlet_enthalpy_j_kg=kjkg_to_jkg(h_in),
            )
            self.cooling_outputs["w"].set(f"{capacity:.3f}")
            self.cooling_outputs["kw"].set(f"{w_to_kw(capacity):.3f}")
            if h_out < h_in:
                messagebox.showwarning(
                    WARNING_TITLE,
                    "\u5f53\u524d\u7113\u5dee\u4e3a\u8d1f\uff0c\u5236\u51b7\u91cf\u4e3a\u8d1f\uff0c\u8bf7\u68c0\u67e5\u8f93\u5165\u72b6\u6001\u70b9\u3002",
                    parent=self,
                )
        except Exception as exc:
            self._show_error(str(exc))
