// Isolated ns-3 fixture, never a research scenario.
// One process per mode; only 3 nodes/2 channels, no applications or packet sends.
#include "ns3/simulator.h"
#include "ns3/node-container.h"
#include "ns3/point-to-point-helper.h"
#include <cstdio>
using namespace ns3;
int main ()
{
  NodeContainer nodes;
  nodes.Create (3);
  PointToPointHelper link;
  link.Install (nodes.Get (0), nodes.Get (1));
  link.Install (nodes.Get (1), nodes.Get (2));
  Simulator::Run ();
  Simulator::Destroy ();
  // Do not query potentially lazy singleton lists after Destroy.
  std::fprintf (stderr, "G3W_FIXTURE_RETURN\n");
  return 0;
}
