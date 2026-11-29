document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.getElementById("adminSidebar");
    const menuToggle = document.getElementById("adminMenuToggle");

    // Sidebar functionality
    if (sidebar && menuToggle) {
        menuToggle.addEventListener("click", function () {
            const isOpen = sidebar.classList.toggle("show");
            menuToggle.setAttribute("aria-expanded", isOpen);
        });

        const navigationLinks = sidebar.querySelectorAll(".admin-nav-link");
        navigationLinks.forEach(function (link) {
            link.addEventListener("click", function () {
                sidebar.classList.remove("show");
                menuToggle.setAttribute("aria-expanded", "false");
            });
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                sidebar.classList.remove("show");
                menuToggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    // Flash messages
    const flashMessages = document.querySelectorAll(".flash-message");
    flashMessages.forEach(function (message) {
        setTimeout(function () {
            message.classList.add("flash-hiding");
            setTimeout(function () {
                message.remove();
            }, 400);
        }, 4000);
    });

    // Citizens page: search and account status filtering
    const citizenSearch = document.getElementById("citizenSearch");
    const citizenStatusFilter = document.getElementById("citizenStatusFilter");
    const citizenCards = document.querySelectorAll("[data-citizen-card]");
    const citizenGroups = document.querySelectorAll("[data-citizen-group]");
    const citizenNoResults = document.getElementById("citizenNoResults");

    if (citizenSearch && citizenStatusFilter) {

        function filterCitizens() {
            const searchTerm = citizenSearch.value.trim().toLowerCase();
            const selectedStatus = citizenStatusFilter.value;

            let visibleCount = 0;

            // Filter individual citizen cards
            citizenCards.forEach(function (card) {
                const searchData = card.dataset.search || "";
                const accountStatus = card.dataset.status;

                const matchesSearch = searchData.includes(searchTerm);

                const matchesStatus =
                    selectedStatus === "all" ||
                    accountStatus === selectedStatus;

                const visible = matchesSearch && matchesStatus;

                card.hidden = !visible;

                if (visible) {
                    visibleCount++;
                }
            });

            // Hide sections that have no matching citizens
            citizenGroups.forEach(function (group) {
                const visibleCards = group.querySelectorAll(
                    "[data-citizen-card]:not([hidden])"
                );

                group.hidden = visibleCards.length === 0;
            });

            // Display the no-results message when necessary
            if (citizenNoResults) {
                citizenNoResults.hidden = visibleCount !== 0;
            }
        }

        citizenSearch.addEventListener("input", filterCitizens);
        citizenStatusFilter.addEventListener("change", filterCitizens);

        // Apply initial filtering
        filterCitizens();
    }

    // Applications page: dependent category, service and option filters
    const categoryFilter = document.getElementById("category_id");
    const serviceFilter = document.getElementById("service_id");
    const optionFilter = document.getElementById("option_id");

    if (categoryFilter && serviceFilter && optionFilter) {
        function filterApplicationOptions() {
            const selectedCategory = categoryFilter.value;
            const selectedService = serviceFilter.value;

            // Filter services by selected category
            Array.from(serviceFilter.options).forEach(function (option) {
                if (!option.value) return;

                const matchesCategory =
                    !selectedCategory ||
                    option.dataset.categoryId === selectedCategory;

                option.hidden = !matchesCategory;
                option.disabled = !matchesCategory;
            });

            // Clear service if it no longer belongs to the category
            const selectedServiceOption =
                serviceFilter.options[serviceFilter.selectedIndex];

            if (
                selectedService &&
                selectedServiceOption &&
                selectedServiceOption.disabled
            ) {
                serviceFilter.value = "";
            }

            const activeService = serviceFilter.value;

            // Filter options by selected service
            Array.from(optionFilter.options).forEach(function (option) {
                if (!option.value) return;

                const matchesService =
                    !activeService ||
                    option.dataset.serviceId === activeService;

                option.hidden = !matchesService;
                option.disabled = !matchesService;
            });

            // Clear an option that no longer belongs to the service
            const selectedOption =
                optionFilter.options[optionFilter.selectedIndex];

            if (selectedOption && selectedOption.disabled) {
                optionFilter.value = "";
            }
        }

        categoryFilter.addEventListener(
            "change",
            filterApplicationOptions
        );

        serviceFilter.addEventListener(
            "change",
            filterApplicationOptions
        );

        // Apply filters when the page initially loads
        filterApplicationOptions();
    }
});
