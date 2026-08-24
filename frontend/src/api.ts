export const reconcileData = async (gatewayFile: File, bankFile: File) => {
  const formData = new FormData();
  formData.append('gateway_file', gatewayFile);
  formData.append('bank_file', bankFile);

  try {
    const response = await fetch('/api/reconcile', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      let errorMessage = `Server error (${response.status}): ${response.statusText}`;
      try {
        const errorData = await response.json();
        errorMessage = errorData.detail || errorMessage;
      } catch {
        // Response was HTML (e.g. 504 timeout) — use the status text
      }
      throw new Error(errorMessage);
    }

    return await response.json();
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Failed to connect to the reconciliation engine.');
  }
};
