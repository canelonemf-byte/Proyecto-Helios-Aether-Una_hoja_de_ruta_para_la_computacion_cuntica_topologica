OPENQASM 2.0;
include "qelib1.inc";
// Proyecto Helios-Aether: Circuito Equivalente de Braiding No Abeliano (4 Modos de Majorana -> 2 Qubits)
// Autoría: Lázaro López Paz (El Prat de Llobregat, Barcelona, España) & Inteligencia Artificial
// Secuencia: B_23 * B_12 sobre |+0> con lectura interferométrica en base X (H en q[0])
qreg q[2];
creg c[2];

h q[0];

// Trenzado B_12 = exp((pi/4) * gamma_1 * gamma_2)
rz(-pi/2) q[0];

// Trenzado B_23 = exp((pi/4) * gamma_2 * gamma_3)
h q[0];
h q[1];
cx q[0], q[1];
rz(-pi/2) q[1];
cx q[0], q[1];
h q[0];
h q[1];

h q[0];

measure q[0] -> c[0];
measure q[1] -> c[1];
