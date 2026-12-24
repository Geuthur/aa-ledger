// Third Party
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

// AA Ledger
import type { FinanceSchema } from "@/Api/schema";
import FinanceBreakdown from "@/Components/Finance/FinanceBreakdown";

const finance = (overrides: Partial<FinanceSchema> = {}): FinanceSchema => ({
  income: 1300,
  costs: 250,
  net: 1050,
  balance: 6000,
  periods: [],
  categories: [
    { category: "BOUNTY", label: "Bounty", income: 650, costs: 0 },
    { category: "ESS", label: "ESS", income: 195, costs: 0 },
    { category: "MARKET", label: "Market", income: 455, costs: 50 },
    { category: "PRODUCTION", label: "Industry", income: 0, costs: 200 },
  ],
  divisions: [],
  ...overrides,
});

describe("FinanceBreakdown", () => {
  it("lists income and costs by category, largest first", () => {
    // Test Action
    render(<FinanceBreakdown finance={finance()} />);

    // Expected Result
    const labels = screen.getAllByText(/^(Bounty|ESS|Market|Industry)$/).map((el) => el.textContent);
    expect(labels).toEqual(["Bounty", "Market", "ESS", "Industry", "Market"]);
  });

  it("groups small categories as Other", () => {
    // Test Data
    const categories = Array.from({ length: 8 }, (_, index) => ({
      category: `C${index}`,
      label: `Category ${index}`,
      income: 100 - index,
      costs: 0,
    }));

    // Test Action
    render(<FinanceBreakdown finance={finance({ categories })} />);

    // Expected Result
    expect(screen.getByText("Category 4")).toBeInTheDocument();
    expect(screen.queryByText("Category 5")).not.toBeInTheDocument();
    expect(screen.getByText("Other")).toBeInTheDocument();
  });

  it("shows the wallet card with PvE share without divisions", () => {
    // Test Action
    render(<FinanceBreakdown finance={finance()} />);

    // Expected Result
    expect(screen.getByText("Wallet balance")).toBeInTheDocument();
    expect(screen.getByText("65%")).toBeInTheDocument();
    expect(screen.queryByText("Wallet divisions")).not.toBeInTheDocument();
  });

  it("counts incursions and missions as PvE and shows small shares with decimals", () => {
    // Test Data
    const categories = [
      { category: "BOUNTY", label: "Bounty", income: 10, costs: 0 },
      { category: "ESS", label: "ESS", income: 6, costs: 0 },
      { category: "INCURSION", label: "Incursion & Insurgency", income: 50, costs: 0 },
      { category: "MISSION_REWARD", label: "Missions", income: 4, costs: 0 },
      { category: "MARKET", label: "Market", income: 9930, costs: 0 },
    ];

    // Test Action
    render(<FinanceBreakdown finance={finance({ categories })} />);

    // Expected Result
    expect(screen.getByText("0.7%")).toBeInTheDocument();
    expect(screen.getByText(/0\.06%/)).toBeInTheDocument();
    expect(screen.getByText(/99%/)).toBeInTheDocument();
  });

  it("leaves out the wallet balance before it was fetched", () => {
    // Test Action
    render(<FinanceBreakdown finance={finance({ balance: null })} />);

    // Expected Result
    expect(screen.queryByText("Wallet balance")).not.toBeInTheDocument();
    expect(screen.getByText("Net result")).toBeInTheDocument();
  });

  it("shows the divisions table of a corporation", () => {
    // Test Data
    const divisions = [
      { division_id: 1, name: "Master Wallet", balance: 5000, net: 1250 },
      { division_id: 2, name: "2. Division", balance: 1000, net: -200 },
    ];

    // Test Action
    render(<FinanceBreakdown finance={finance({ divisions })} />);

    // Expected Result
    expect(screen.getByText("Wallet divisions")).toBeInTheDocument();
    expect(screen.getByText("Master Wallet")).toBeInTheDocument();
    expect(screen.getByText("2. Division")).toBeInTheDocument();
    expect(screen.queryByText("Wallet balance")).not.toBeInTheDocument();
  });
});
