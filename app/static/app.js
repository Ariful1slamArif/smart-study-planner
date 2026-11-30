const deadlineInput = document.querySelector("#deadline");

if (deadlineInput && !deadlineInput.value) {
  const today = new Date();
  const suggested = new Date(today.getFullYear(), today.getMonth(), today.getDate() + 7);
  const localDate = new Date(suggested.getTime() - suggested.getTimezoneOffset() * 60000)
    .toISOString()
    .split("T")[0];
  deadlineInput.value = localDate;
}
