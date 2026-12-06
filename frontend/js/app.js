/**
 * Aplicación frontend — Reto 1 Video (Hackathon IA 2026)
 *
 * Carga salida.json, popula las métricas, muestra el video
 * y gestiona el visor JSON con copia al portapapeles.
 */

(function () {
  "use strict";

  // Elementos del DOM
  const elTotal = document.getElementById("total-objetos");
  const elCarros = document.getElementById("val-carros");
  const elMotos = document.getElementById("val-motos");
  const elAutobuses = document.getElementById("val-autobuses");
  const elPersonas = document.getElementById("val-personas");
  const elInfracciones = document.getElementById("val-infracciones");
  const elCodigoJson = document.getElementById("codigo-json");
  const btnCopiarJson = document.getElementById("btn-copiar-json");
  const btnDescargar = document.getElementById("btn-descargar");
  const video = document.getElementById("video-reproductor");
  const ctxGrafico = document.getElementById("grafico-barras");

  let instanciaGrafico = null;

  // Mapeo de claves del JSON a elementos del DOM
  const MAPA_METRICAS = {
    carros: elCarros,
    motos: elMotos,
    autobuses: elAutobuses,
    personas: elPersonas,
    infracciones: elInfracciones,
  };

  /**
   * Formatea un número con separadores de miles (puntos).
   */
  function formatearNumero(n) {
    return n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  /**
   * Carga salida.json y renderiza toda la interfaz.
   */
  async function cargarSalida() {
    try {
      const respuesta = await fetch("../salida.json", {
        cache: "no-cache",
      });

      if (!respuesta.ok) {
        throw new Error(`No se pudo leer salida.json (${respuesta.status})`);
      }

      const datos = await respuesta.json();

      // Validar campos mínimos
      if (!datos.cuentas || typeof datos.cuentas !== "object") {
        throw new Error("El campo 'cuentas' no es válido en salida.json");
      }

      // Calcular total
      const cuentas = datos.cuentas;
      const total =
        (cuentas.carros || 0) +
        (cuentas.motos || 0) +
        (cuentas.autobuses || 0) +
        (cuentas.personas || 0) +
        (cuentas.infracciones || 0);

      // Renderizar hero
      if (elTotal) {
        elTotal.textContent = formatearNumero(total);
      }

      // Renderizar métricas
      Object.entries(MAPA_METRICAS).forEach(([clave, elemento]) => {
        if (elemento && cuentas[clave] !== undefined) {
          elemento.textContent = formatearNumero(cuentas[clave]);
        }
      });

      // Dibujar gráfico de barras horizontales
      dibujarGrafico(cuentas);

      // Renderizar JSON con formato bonito
      if (elCodigoJson) {
        elCodigoJson.textContent = JSON.stringify(datos, null, 2);
      }

      // Configurar botón de descarga
      if (btnDescargar) {
        const blob = new Blob([JSON.stringify(datos, null, 2)], {
          type: "application/json",
        });
        const url = URL.createObjectURL(blob);
        btnDescargar.onclick = () => {
          const a = document.createElement("a");
          a.href = url;
          a.download = "salida.json";
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          URL.revokeObjectURL(url);
        };
      }

      // Configurar botón de copiar JSON
      if (btnCopiarJson && elCodigoJson) {
        btnCopiarJson.onclick = async () => {
          try {
            await navigator.clipboard.writeText(elCodigoJson.textContent);
            const textoOriginal = btnCopiarJson.textContent;
            btnCopiarJson.textContent = "¡Copiado!";
            setTimeout(() => {
              btnCopiarJson.textContent = textoOriginal;
            }, 1500);
          } catch (err) {
            console.error("No se pudo copiar al portapapeles:", err);
          }
        };
      }

      // Configurar video
      if (video) {
        video.addEventListener("loadedmetadata", () => {
          // El video ya tiene su poster y controles; nada extra necesario
        });
      }
    } catch (err) {
      console.error("Error cargando salida.json:", err);
      if (elTotal) elTotal.textContent = "Error";
      if (elCodigoJson) {
        elCodigoJson.textContent = `// Error al cargar salida.json:\n// ${err.message}`;
      }
    }
  }

  /**
   * Dibuja (o actualiza) un gráfico de barras horizontales con Chart.js.
   */
  function dibujarGrafico(cuentas) {
    const labels = ["Carros", "Motos", "Autobuses", "Personas", "Infracciones"];
    const valores = [
      cuentas.carros || 0,
      cuentas.motos || 0,
      cuentas.autobuses || 0,
      cuentas.personas || 0,
      cuentas.infracciones || 0,
    ];
    const colores = [
      "rgba(30, 58, 95, 0.8)",
      "rgba(30, 58, 95, 0.8)",
      "rgba(30, 58, 95, 0.8)",
      "rgba(30, 58, 95, 0.8)",
      "rgba(185, 28, 28, 0.8)",
    ];

    const config = {
      type: "bar",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Conteo",
            data: valores,
            backgroundColor: colores,
            borderColor: colores.map((c) => c.replace("0.8", "1")),
            borderWidth: 1,
            borderRadius: 4,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false,
          },
          tooltip: {
            enabled: true,
          },
        },
        scales: {
          x: {
            beginAtZero: true,
            ticks: {
              stepSize: 1,
              font: {
                family: "'Inter', sans-serif",
                size: 11,
              },
            },
            grid: {
              drawBorder: false,
            },
          },
          y: {
            ticks: {
              font: {
                family: "'Source Serif 4', serif",
                size: 13,
                weight: 600,
              },
            },
            grid: {
              drawBorder: false,
            },
          },
        },
        animation: {
          duration: 800,
        },
      },
    };

    if (instanciaGrafico) {
      instanciaGrafico.destroy();
    }

    instanciaGrafico = new Chart(ctxGrafico, config);
  }

  // Iniciar cuando el DOM esté listo
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", cargarSalida);
  } else {
    cargarSalida();
  }
})();
