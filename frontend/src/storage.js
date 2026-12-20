import { api, cloudMode } from "./api.js";

export { cloudMode };
let cloudDonations = [];
let cloudRequests = [];

export async function loadCloudData() {
  if (!cloudMode) return;
  const data = await api("/dashboard");
  if (!Array.isArray(data.donations) || !Array.isArray(data.requests)) {
    throw new Error("Invalid cloud dashboard response");
  }
  cloudDonations = data.donations;
  cloudRequests = data.requests;
}

const DONATION_KEY = "warmconnect_donations";
const REQUEST_KEY = "warmconnect_requests";

export const ITEMS = [
  "Blankets",
  "Jackets",
  "Sweaters",
  "Winter Caps",
  "Socks",
  "Gloves",
];

function readData(key) {
  try {
    const stored = localStorage.getItem(key);

    if (!stored) {
      return [];
    }

    const parsed = JSON.parse(stored);

    return Array.isArray(parsed) ? parsed : [];
  } catch (error) {
    console.error("Storage read error:", error);
    return [];
  }
}

function saveData(key, data) {
  localStorage.setItem(key, JSON.stringify(data));
}

export function getDonations() {
  return cloudMode ? cloudDonations : readData(DONATION_KEY);
}

export function getRequests() {
  return cloudMode ? cloudRequests : readData(REQUEST_KEY);
}

export async function addDonation(donation) {
  if (cloudMode) {
    const record = await api("/donations", "POST", donation);
    cloudDonations = [record, ...cloudDonations];
    return record;
  }
  const record = {
    ...donation,
    quantity: Number(donation.quantity),
    id: crypto.randomUUID(),
    status: "Pending",
    createdAt: new Date().toISOString(),
  };

  const donations = getDonations();

  saveData(DONATION_KEY, [record, ...donations]);

  return record;
}

export async function addRequest(request) {
  if (cloudMode) {
    const record = await api("/requests", "POST", request);
    cloudRequests = [record, ...cloudRequests];
    return record;
  }
  const requiredQuantity = Number(request.requiredQuantity);
  const availableStock = Number(request.availableStock);

  const record = {
    ...request,
    beneficiaries: Number(request.beneficiaries),
    requiredQuantity,
    availableStock,
    shortage: Math.max(0, requiredQuantity - availableStock),
    id: crypto.randomUUID(),
    status: "Pending",
    createdAt: new Date().toISOString(),
  };

  const requests = getRequests();

  saveData(REQUEST_KEY, [record, ...requests]);

  return record;
}

export function getDashboardStats() {
  const donations = getDonations();
  const requests = getRequests();

  return {
    totalDonations: donations.length,
    totalRequests: requests.length,

    totalItems: donations.reduce(
      (sum, donation) => sum + (Number(donation.quantity) || 0),
      0
    ),

    totalShortage: requests.reduce(
      (sum, request) => sum + (Number(request.shortage) || 0),
      0
    ),

    beneficiaries: requests.reduce(
      (sum, request) => sum + (Number(request.beneficiaries) || 0),
      0
    ),

    criticalRequests: requests.filter(
      (request) => request.urgency === "Critical"
    ).length,

    organizations: new Set(
      requests.map((request) => request.organization)
    ).size,
  };
}

