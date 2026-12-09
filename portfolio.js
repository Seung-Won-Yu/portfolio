if (document.body.classList.contains("profile-page")) {
  const movedSections = {
    "#skills": "skills.html",
    "#projects": "projects.html",
    "#all-projects": "projects.html#all-projects",
  };
  const destination = movedSections[location.hash];
  if (destination) {
    const url = new URL(destination, location.href);
    url.searchParams.set("v", document.body.dataset.pageVersion);
    location.replace(url);
  }
}
