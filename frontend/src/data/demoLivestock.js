export const dashboardStats = [
  { label: "Total Animals", value: 128, indicator: "+12%", tone: "green" },
  { label: "Total Cattle", value: 76, indicator: "59.4%", tone: "blue" },
  { label: "Total Buffaloes", value: 52, indicator: "40.6%", tone: "amber" },
  { label: "Vaccinated Animals", value: 113, indicator: "88.3%", tone: "green" },
  { label: "Pending Vaccinations", value: 15, indicator: "11.7%", tone: "red" },
  { label: "Active Breeding Records", value: 27, indicator: "+6", tone: "violet" },
  { label: "Registered Owners", value: 34, indicator: "+4", tone: "blue" },
  { label: "Healthy Animals", value: 121, indicator: "94.5%", tone: "green" }
];

export const cattleRecords = [
  { id: "COW-001", breed: "Gir Cow", age: "3 Years", gender: "Female", milkYield: "16 L/day", location: "Gujarat", health: "Healthy", vaccination: "Complete" },
  { id: "COW-002", breed: "Sahiwal Cow", age: "4 Years", gender: "Female", milkYield: "14 L/day", location: "Punjab", health: "Healthy", vaccination: "Complete" },
  { id: "COW-003", breed: "Red Sindhi Cow", age: "5 Years", gender: "Female", milkYield: "12 L/day", location: "Rajasthan", health: "Healthy", vaccination: "Due Soon" },
  { id: "COW-004", breed: "Kankrej Cow", age: "4 Years", gender: "Female", milkYield: "11 L/day", location: "Gujarat", health: "Healthy", vaccination: "Complete" },
  { id: "COW-005", breed: "Tharparkar Cow", age: "6 Years", gender: "Female", milkYield: "10 L/day", location: "Rajasthan", health: "Healthy", vaccination: "Complete" },
  { id: "COW-006", breed: "Ongole Cow", age: "3 Years", gender: "Female", milkYield: "9 L/day", location: "Andhra Pradesh", health: "Healthy", vaccination: "Pending" },
  { id: "COW-007", breed: "Hariana Cow", age: "5 Years", gender: "Female", milkYield: "8 L/day", location: "Haryana", health: "Observation", vaccination: "Complete" },
  { id: "COW-008", breed: "Rathi Cow", age: "4 Years", gender: "Female", milkYield: "13 L/day", location: "Rajasthan", health: "Healthy", vaccination: "Complete" },
  { id: "COW-009", breed: "Deoni Cow", age: "5 Years", gender: "Female", milkYield: "9 L/day", location: "Maharashtra", health: "Healthy", vaccination: "Complete" },
  { id: "COW-010", breed: "Hallikar Cow", age: "3 Years", gender: "Female", milkYield: "7 L/day", location: "Karnataka", health: "Healthy", vaccination: "Pending" }
];

export const buffaloRecords = [
  { id: "BUF-001", breed: "Murrah Buffalo", age: "4 Years", gender: "Female", milkYield: "18 L/day", location: "Telangana", health: "Healthy", vaccination: "Complete" },
  { id: "BUF-002", breed: "Jaffarabadi Buffalo", age: "5 Years", gender: "Female", milkYield: "15 L/day", location: "Gujarat", health: "Healthy", vaccination: "Complete" },
  { id: "BUF-003", breed: "Surti Buffalo", age: "4 Years", gender: "Female", milkYield: "12 L/day", location: "Gujarat", health: "Healthy", vaccination: "Due Soon" },
  { id: "BUF-004", breed: "Banni Buffalo", age: "6 Years", gender: "Female", milkYield: "14 L/day", location: "Gujarat", health: "Healthy", vaccination: "Complete" },
  { id: "BUF-005", breed: "Nili-Ravi Buffalo", age: "5 Years", gender: "Female", milkYield: "16 L/day", location: "Punjab", health: "Healthy", vaccination: "Complete" },
  { id: "BUF-006", breed: "Mehsana Buffalo", age: "4 Years", gender: "Female", milkYield: "13 L/day", location: "Gujarat", health: "Observation", vaccination: "Pending" },
  { id: "BUF-007", breed: "Pandharpuri Buffalo", age: "3 Years", gender: "Female", milkYield: "10 L/day", location: "Maharashtra", health: "Healthy", vaccination: "Complete" },
  { id: "BUF-008", breed: "Nagpuri Buffalo", age: "5 Years", gender: "Female", milkYield: "9 L/day", location: "Maharashtra", health: "Healthy", vaccination: "Complete" },
  { id: "BUF-009", breed: "Bhadawari Buffalo", age: "4 Years", gender: "Female", milkYield: "8 L/day", location: "Uttar Pradesh", health: "Healthy", vaccination: "Pending" },
  { id: "BUF-010", breed: "Toda Buffalo", age: "6 Years", gender: "Female", milkYield: "7 L/day", location: "Tamil Nadu", health: "Healthy", vaccination: "Complete" }
];

export const allDemoAnimals = [...cattleRecords, ...buffaloRecords];
