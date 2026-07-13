import { useState } from "react";
import { FaArrowUpRightFromSquare, FaChevronDown, FaFileCircleCheck, FaHandHoldingDollar, FaLandmark, FaSeedling } from "react-icons/fa6";

const schemes = [
  {
    name: "Rashtriya Gokul Mission",
    benefits: ["Breed improvement", "AI support", "Genetic enhancement"],
    eligibility: "Farmers, registered cattle owners, AI technicians, and institutions working with indigenous bovine breeds.",
    documents: ["Aadhaar card", "Animal registration proof", "Bank passbook", "Land or shed details", "Veterinary certificate"],
    process: "Contact the local Animal Husbandry Department, verify breed and owner details, submit documents, and complete field inspection.",
    website: "https://dahd.nic.in/"
  },
  {
    name: "National Livestock Mission",
    benefits: ["Infrastructure support", "Fodder development"],
    eligibility: "Individuals, FPOs, SHGs, cooperatives, and entrepreneurs developing livestock infrastructure or feed resources.",
    documents: ["Identity proof", "Project report", "Bank details", "Land documents", "Enterprise registration"],
    process: "Prepare a project proposal, apply through the state implementing agency or online portal, and complete bank appraisal.",
    website: "https://nlm.udyamimitra.in/"
  },
  {
    name: "Dairy Entrepreneurship Development Scheme",
    benefits: ["Dairy farm subsidy", "Equipment support"],
    eligibility: "Farmers, dairy entrepreneurs, SHGs, cooperatives, and producer companies setting up small dairy units.",
    documents: ["Aadhaar card", "Project estimate", "Bank loan sanction", "Animal purchase record", "Caste certificate if applicable"],
    process: "Submit the dairy project to a participating bank, obtain loan sanction, and claim subsidy through NABARD-linked channels.",
    website: "https://www.nabard.org/"
  },
  {
    name: "Livestock Insurance Scheme",
    benefits: ["Animal protection", "Risk reduction"],
    eligibility: "Cattle and buffalo owners insuring healthy registered animals through approved insurance providers.",
    documents: ["Animal health certificate", "Ear tag details", "Owner ID proof", "Photograph of animal", "Bank account details"],
    process: "Get the animal examined by a veterinarian, tag the animal, choose coverage, and complete premium payment.",
    website: "https://dahd.nic.in/"
  },
  {
    name: "Kisan Credit Card for Animal Husbandry",
    benefits: ["Working capital", "Low-interest loans"],
    eligibility: "Farmers and livestock owners needing short-term credit for feed, healthcare, breeding, and dairy operations.",
    documents: ["KCC application form", "Aadhaar card", "Land or tenancy proof", "Animal ownership proof", "Bank account details"],
    process: "Apply at a bank branch or through the local agriculture office, submit livestock details, and complete credit appraisal.",
    website: "https://www.myscheme.gov.in/"
  }
];

export default function SubsidyRecommendations() {
  const [open, setOpen] = useState(schemes[0].name);

  return (
    <div className="grid gap-4">
      <section className="panel bg-white/86">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-bold uppercase tracking-wide text-leaf">Government scheme guidance</p>
            <h2 className="mt-1 text-3xl font-bold text-ink">Subsidy Recommendations</h2>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-stone-600">
              Curated livestock schemes for breed improvement, dairy infrastructure, animal insurance, and farmer credit support.
            </p>
          </div>
          <div className="grid h-14 w-14 place-items-center rounded-2xl bg-leaf text-white shadow-lg">
            <FaLandmark className="h-7 w-7" />
          </div>
        </div>
      </section>

      <div className="grid gap-3">
        {schemes.map((scheme) => {
          const isOpen = open === scheme.name;
          return (
            <article key={scheme.name} className="panel overflow-hidden p-0">
              <button
                type="button"
                onClick={() => setOpen(isOpen ? "" : scheme.name)}
                className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left"
              >
                <span>
                  <span className="flex items-center gap-2 text-lg font-bold text-ink"><FaHandHoldingDollar className="text-leaf" /> {scheme.name}</span>
                  <span className="mt-2 flex flex-wrap gap-2">
                    {scheme.benefits.map((benefit) => (
                      <span key={benefit} className="rounded-full bg-[#e8f5e9] px-3 py-1 text-xs font-bold text-leaf">{benefit}</span>
                    ))}
                  </span>
                </span>
                <FaChevronDown className={`h-4 w-4 shrink-0 text-leaf transition ${isOpen ? "rotate-180" : ""}`} />
              </button>
              {isOpen && (
                <div className="grid gap-4 border-t border-green-100 bg-white/72 px-5 py-5 lg:grid-cols-3">
                  <InfoBlock title="Eligibility" text={scheme.eligibility} />
                  <ListBlock title="Required Documents" items={scheme.documents} />
                  <div className="rounded-xl bg-[#f5faf5] p-4">
                    <h3 className="flex items-center gap-2 font-bold text-ink"><FaSeedling className="text-leaf" /> Application Process</h3>
                    <p className="mt-2 text-sm leading-6 text-stone-600">{scheme.process}</p>
                    <a href={scheme.website} target="_blank" rel="noreferrer" className="mt-4 inline-flex items-center gap-2 rounded-lg bg-leaf px-3 py-2 text-sm font-bold text-white">
                      Official Website <FaArrowUpRightFromSquare className="h-3.5 w-3.5" />
                    </a>
                  </div>
                </div>
              )}
            </article>
          );
        })}
      </div>
    </div>
  );
}

function InfoBlock({ title, text }) {
  return (
    <div className="rounded-xl bg-[#f5faf5] p-4">
      <h3 className="font-bold text-ink">{title}</h3>
      <p className="mt-2 text-sm leading-6 text-stone-600">{text}</p>
    </div>
  );
}

function ListBlock({ title, items }) {
  return (
    <div className="rounded-xl bg-[#f5faf5] p-4">
      <h3 className="flex items-center gap-2 font-bold text-ink"><FaFileCircleCheck className="text-leaf" /> {title}</h3>
      <div className="mt-3 grid gap-2">
        {items.map((item) => (
          <div key={item} className="rounded-lg bg-white px-3 py-2 text-sm font-semibold text-stone-700">{item}</div>
        ))}
      </div>
    </div>
  );
}
