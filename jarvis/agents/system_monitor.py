from __future__ import annotations

import asyncio
import logging
from typing import Any

from jarvis.agents.base import BaseAgent

logger = logging.getLogger("jarvis.agents")


class SystemMonitorAgent(BaseAgent):
    name = "system_monitor"
    description = "Monitors system resources and status"

    async def get_info(self, info_type: str = "all", **kwargs: Any) -> dict[str, Any]:
        result = {}
        if info_type in ("cpu", "all"):
            result["cpu"] = await self._get_cpu_info()
        if info_type in ("memory", "all"):
            result["memory"] = await self._get_memory_info()
        if info_type in ("disk", "all"):
            result["disk"] = await self._get_disk_info()
        if info_type in ("gpu", "all"):
            result["gpu"] = await self._get_gpu_info()
        if info_type in ("processes", "all"):
            result["processes"] = await self._get_process_info()
        if info_type in ("packages", "all"):
            result["packages"] = await self._get_package_updates()
        if info_type in ("network", "all"):
            result["network"] = await self._get_network_info()
        return result

    async def _get_cpu_info(self) -> dict[str, Any]:
        try:
            proc = await asyncio.create_subprocess_shell(
                "cat /proc/loadavg",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            load = stdout.decode().strip().split()[:3]

            temp_proc = await asyncio.create_subprocess_shell(
                "cat /sys/class/thermal/thermal_zone*/temp 2>/dev/null || echo 'N/A'",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            temp_out, _ = await temp_proc.communicate()
            temps = temp_out.decode().strip().split("\n")
            cpu_temp = None
            for t in temps:
                try:
                    cpu_temp = round(int(t.strip()) / 1000, 1)
                    break
                except (ValueError, IndexError):
                    continue

            cpu_proc = await asyncio.create_subprocess_shell(
                "grep -c ^processor /proc/cpuinfo",
                stdout=asyncio.subprocess.PIPE,
            )
            cpu_out, _ = await cpu_proc.communicate()
            cores = int(cpu_out.decode().strip())

            return {
                "load_1min": float(load[0]) if len(load) > 0 else None,
                "load_5min": float(load[1]) if len(load) > 1 else None,
                "load_15min": float(load[2]) if len(load) > 2 else None,
                "cores": cores,
                "temperature_celsius": cpu_temp,
            }
        except Exception as e:
            logger.error("CPU info error: %s", e)
            return {"error": str(e)}

    async def _get_memory_info(self) -> dict[str, Any]:
        try:
            proc = await asyncio.create_subprocess_shell(
                "free -b",
                stdout=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            lines = stdout.decode().strip().split("\n")
            mem_line = lines[1].split()
            swap_line = lines[2].split() if len(lines) > 2 else []

            def to_gb(val: str) -> float:
                return round(int(val) / (1024**3), 2)

            return {
                "total_gb": to_gb(mem_line[1]) if len(mem_line) > 1 else None,
                "used_gb": to_gb(mem_line[2]) if len(mem_line) > 2 else None,
                "free_gb": to_gb(mem_line[3]) if len(mem_line) > 3 else None,
                "available_gb": to_gb(mem_line[6]) if len(mem_line) > 6 else None,
                "percent_used": round(int(mem_line[2]) / int(mem_line[1]) * 100, 1) if len(mem_line) > 2 else None,
                "swap_total_gb": to_gb(swap_line[1]) if len(swap_line) > 1 else None,
                "swap_used_gb": to_gb(swap_line[2]) if len(swap_line) > 2 else None,
            }
        except Exception as e:
            logger.error("Memory info error: %s", e)
            return {"error": str(e)}

    async def _get_disk_info(self) -> dict[str, Any]:
        try:
            proc = await asyncio.create_subprocess_shell(
                "df -h / /home 2>/dev/null || df -h /",
                stdout=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            lines = stdout.decode().strip().split("\n")[1:]

            disks = []
            for line in lines:
                parts = line.split()
                if len(parts) >= 6:
                    disks.append({
                        "filesystem": parts[0],
                        "size": parts[1],
                        "used": parts[2],
                        "available": parts[3],
                        "use_percent": parts[4],
                        "mount": parts[5],
                    })
            return {"disks": disks}
        except Exception as e:
            logger.error("Disk info error: %s", e)
            return {"error": str(e)}

    async def _get_gpu_info(self) -> dict[str, Any]:
        try:
            proc = await asyncio.create_subprocess_shell(
                "lspci -nn | grep -i 'vga\\|3d\\|display' 2>/dev/null || echo 'GPU info unavailable'",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            gpu_info = stdout.decode().strip()

            temp_proc = await asyncio.create_subprocess_shell(
                "cat /sys/class/drm/card*/device/hwmon/hwmon*/temp1_input 2>/dev/null || echo ''",
                stdout=asyncio.subprocess.PIPE,
            )
            temp_out, _ = await temp_proc.communicate()
            gpu_temp = None
            try:
                temp_str = temp_out.decode().strip()
                if temp_str:
                    gpu_temp = round(int(temp_str.split("\n")[0]) / 1000, 1)
            except (ValueError, IndexError):
                pass

            return {
                "device": gpu_info.split("\n")[0] if gpu_info else "Unknown",
                "temperature_celsius": gpu_temp,
            }
        except Exception as e:
            logger.error("GPU info error: %s", e)
            return {"error": str(e)}

    async def _get_process_info(self) -> dict[str, Any]:
        try:
            proc = await asyncio.create_subprocess_shell(
                "ps aux --sort=-%mem | head -11",
                stdout=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            lines = stdout.decode().strip().split("\n")

            processes = []
            for line in lines[1:]:
                parts = line.split(None, 10)
                if len(parts) >= 11:
                    processes.append({
                        "user": parts[0],
                        "pid": int(parts[1]),
                        "cpu_percent": parts[2],
                        "mem_percent": parts[3],
                        "vsz": parts[4],
                        "rss": parts[5],
                        "command": parts[10][:80],
                    })
            return {"processes": processes, "count": len(processes)}
        except Exception as e:
            logger.error("Process info error: %s", e)
            return {"error": str(e)}

    async def _get_package_updates(self) -> dict[str, Any]:
        try:
            proc = await asyncio.create_subprocess_shell(
                "pacman -Qu 2>/dev/null | head -20 || echo 'No updates or pacman not available'",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await proc.communicate()
            output = stdout.decode().strip()

            if not output or "No updates" in output:
                return {"updates_available": False, "packages": []}

            packages = []
            for line in output.split("\n"):
                parts = line.split()
                if len(parts) >= 2:
                    packages.append({
                        "name": parts[0],
                        "current_version": parts[1] if len(parts) > 1 else "?",
                        "new_version": parts[2] if len(parts) > 2 else parts[1] if len(parts) > 1 else "?",
                    })

            return {
                "updates_available": len(packages) > 0,
                "count": len(packages),
                "packages": packages,
            }
        except Exception as e:
            logger.error("Package update check failed: %s", e)
            return {"error": str(e)}

    async def _get_network_info(self) -> dict[str, Any]:
        try:
            hostname_proc = await asyncio.create_subprocess_shell(
                "hostname",
                stdout=asyncio.subprocess.PIPE,
            )
            host_out, _ = await hostname_proc.communicate()
            hostname = host_out.decode().strip()

            ip_proc = await asyncio.create_subprocess_shell(
                "ip -4 addr show | grep -oP 'inet \\K[^/]+' | head -3 || echo 'No IP'",
                stdout=asyncio.subprocess.PIPE,
            )
            ip_out, _ = await ip_proc.communicate()
            ip_addresses = ip_out.decode().strip().split("\n")

            return {
                "hostname": hostname,
                "ip_addresses": [ip for ip in ip_addresses if ip],
            }
        except Exception as e:
            logger.error("Network info error: %s", e)
            return {"error": str(e)}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        info_type = kwargs.get("info_type", kwargs.get("input", "all"))
        return await self.get_info(info_type)

    def get_capabilities(self) -> list[str]:
        return [
            "system_monitor", "cpu", "memory", "disk", "gpu",
            "processes", "packages", "network",
        ]
