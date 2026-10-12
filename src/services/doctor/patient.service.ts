import { patients } from "@/data/mocks/patients";
export const patientService = {
  // Future FastAPI integration: GET /api/v1/doctor/patients
  async getPatients() {
    return patients;
  },
  // Future FastAPI integration: GET /api/v1/doctor/patients/{id}
  async getPatientById(id: string) {
    return patients.find((patient) => patient.id === id);
  },
};
