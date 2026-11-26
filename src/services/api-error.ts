export class ApiError extends Error {
  constructor(
    public status: number,
    message = "Impossible de charger les données. Veuillez réessayer.",
  ) {
    super(message);
  }
}
