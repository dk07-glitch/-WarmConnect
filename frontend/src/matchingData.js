
export const matchingData = {
  isDemo: true,
  donation: {
    id: "DON-DEMO-001",
    name: "Demo Donor",
    city: "Delhi",
    pincode: "110001",
    item: "Blankets",
    quantity: 100,
  },

  matches: [
    {
      id: "MATCH-001",
      requestId: "REQ-DEMO-001",
      organization: "Hope Winter Shelter",
      organizationType: "Shelter",
      city: "Delhi",
      pincode: "110002",
      item: "Blankets",
      temperature: 4,
      requiredQuantity: 100,
      availableStock: 20,
      shortage: 80,
      beneficiaries: 100,
      urgency: "Critical",
      distance: 5,
      priorityScore: 95,
      recommendedQuantity: 60,
      reason:
        "Severe cold weather, critical urgency, high resource shortage and nearby location.",
      status: "Recommended",
    },

    {
      id: "MATCH-002",
      requestId: "REQ-DEMO-002",
      organization: "Community Relief Centre",
      organizationType: "Community Center",
      city: "Delhi",
      pincode: "110003",
      item: "Blankets",
      temperature: 6,
      requiredQuantity: 70,
      availableStock: 20,
      shortage: 50,
      beneficiaries: 70,
      urgency: "High",
      distance: 12,
      priorityScore: 82,
      recommendedQuantity: 30,
      reason:
        "Low temperature, significant resource shortage and high urgency.",
      status: "Recommended",
    },

    {
      id: "MATCH-003",
      requestId: "REQ-DEMO-003",
      organization: "Helping Hands NGO",
      organizationType: "NGO",
      city: "Noida",
      pincode: "201301",
      item: "Blankets",
      temperature: 8,
      requiredQuantity: 50,
      availableStock: 20,
      shortage: 30,
      beneficiaries: 50,
      urgency: "Medium",
      distance: 20,
      priorityScore: 68,
      recommendedQuantity: 10,
      reason:
        "Moderate urgency and resource shortage with a greater transportation distance.",
      status: "Recommended",
    },
  ],
};

export function getMatchingData() {
  return matchingData;
}

export function getMatchingSummary(data = matchingData) {
  const matches = data.matches;

  const totalAllocated = matches.reduce(
    (sum, match) => sum + match.recommendedQuantity,
    0
  );

  const totalShortage = data.eligibleShortage ?? matches.reduce(
    (sum, match) => sum + match.shortage,
    0
  );

  return {
    totalMatches: matches.length,
    availableItems: data.donation.quantity,
    recommendedItems: totalAllocated,
    remainingItems: Math.max(
      0,
      data.donation.quantity - totalAllocated
    ),
    totalShortage,
    remainingShortage: Math.max(
      0,
      totalShortage - totalAllocated
    ),
    highestScore: Math.max(
      0,
      ...matches.map((match) => match.priorityScore)
    ),
    criticalRequests: data.eligibleCriticalRequests ?? matches.filter(
      (match) => match.urgency === "Critical"
    ).length,
  };
}
