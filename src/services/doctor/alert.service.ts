import { alerts } from "@/data/mocks/alerts";
import { activities } from "@/data/mocks/activities";
import { medicines } from "@/data/mocks/medicines";
import { patients } from "@/data/mocks/patients";
export const alertService = {
  // Future FastAPI integration: GET /api/v1/doctor/alerts
  async getAlerts() {
    return alerts;
  },
  // Future FastAPI integration: GET /api/v1/doctor/alerts/{id}
  async getAlertById(id: string) {
    return alerts.find((alert) => alert.id === id);
  },
  // Future FastAPI integration: GET /api/v1/doctor/dashboard
  async getDashboard() {
    return {
      alerts,
      activities,
      monitored: medicines.length,
      affectedPatients: patients.filter((patient) =>
        patient.activeTreatments.some((treatment) =>
          alerts.some((alert) => alert.medicineId === treatment.medicineId),
        ),
      ).length,
      proposedAlternatives: 2,
    };
  },
};
