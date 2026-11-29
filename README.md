# Documentación
Una herramienta que, conectándose a la API del FMI, extrae datos socioeconómicos y demográficos, luego limpia y procesa los datos para hacer un dashboard en HTML con Plotly. Permite ver la evolución histórica de un país de forma visual y detallada.

## Extracción de datos
[Datos del Banco Mundial (FMI)](https://datos.bancomundial.org/indicador)

## Fundamento matemático

### Alpha de Pareto
Alpha de pareto se define como:
$$\alpha_{pareto}=\frac{1+G}{2G}$$
Siendo $G$ el coef. de Gini (expresado en formato decimal).

### Palma Ratio
El Palma Ratio se define como:
$$P_R=\frac{\text{Decil 10}}{\text{Quintil 1 } + \text{Quintil 2}}= \frac{\text{SI.DST.10TH.10}}{\text{SI.DST.FRST.20 } + \text{SI.DST.2ND.20}}$$

### S80/S20
Este indicador se define matemáticamente como:
$$S80/S20=\frac{\text{ingreso acum. quinto quintil}}{\text{ingreso acum. primer quintil}}=\frac{\text{SI.DST.05TH.20}}{\text{SI.DST.FRST.20}}$$

### PIB Real per cápita Calculado (Deflactación)
El PIB real per cápita ajustado mediante un año base de referencia del Índice de Precios al Consumidor (IPC) se define como:
$$ \text{PIB}_{\text{Real}} = \left(\frac{\text{PIB}_{\text{Nominal}}}{\text{IPC}}\right) \times \text{IPC}_{\text{base}} $$
Siendo $ \text{IPC}_{\text{base}} $ el valor del índice correspondiente al año base seleccionado (por ejemplo, 2010).

### Desviación del PIB Real frente al Ideal
La desviación porcentual entre el PIB real calculado internamente y el valor de referencia estándar (PIB ideal en PPA) se define como:
$$ \text{Desviación (\pp)} = \left(\frac{\text{PIB}_{\text{Real}} - \text{PIB}_{\text{Ideal}}}{\text{PIB}_{\text{Ideal}}}\right) \times 100 $$
